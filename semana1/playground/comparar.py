import statistics
import sys
import time

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen3.5:4b"
GEMINI_MODEL = "models/gemini-3.5-flash-lite"

REPETICIONES = 3  # mediciones por pregunta y modelo
PAUSA_GEMINI_S = 4  # pausa entre llamadas a Gemini para no chocar con el 429

PREGUNTAS = [
    "¿Por qué 2 + 2 es 4?",  # factual
    "Explica cómo demostrar que un triángulo es rectángulo",  # razonamiento
    "Crea un programa en Python, lo más corto posible, que calcule el factorial de un número",
]


def preguntar_ollama(
    http: httpx.Client, pregunta: str, modelo: str = OLLAMA_MODEL
) -> dict:
    cuerpo = {
        "model": modelo,
        "messages": [{"role": "user", "content": pregunta}],
        "stream": False,
        "think": False,
        "options": {"temperature": 0},
    }

    inicio = time.perf_counter()
    try:
        r = http.post("/api/chat", json=cuerpo)
        r.raise_for_status()
    except httpx.ConnectError:
        sys.exit("No pude conectar: ¿está corriendo Ollama?")
    except httpx.TimeoutException:
        sys.exit("Ollama tardó demasiado")
    except httpx.HTTPStatusError as e:
        sys.exit(f"Error {e.response.status_code}: {e.response.text}")
    latencia_ms = (time.perf_counter() - inicio) * 1000

    datos = r.json()
    return {
        "pregunta": pregunta,
        "modelo": modelo,
        "tokens_in": datos.get("prompt_eval_count", 0),
        "tokens_out": datos.get("eval_count", 0),
        "latencia_ms": latencia_ms,  # medido por ti (cliente)
        "servidor_ms": datos["total_duration"] / 1_000_000,  # medido por Ollama
        "carga_ms": datos.get("load_duration", 0)
        / 1_000_000,  # tiempo cargando el modelo
        "texto": datos["message"]["content"],
    }


def preguntar_gemini(
    client: genai.Client, pregunta: str, modelo: str = GEMINI_MODEL
) -> dict:
    inicio = time.perf_counter()
    try:
        response = client.models.generate_content(
            model=modelo,
            contents=pregunta,
            config=types.GenerateContentConfig(temperature=0),
        )
    except errors.APIError as e:
        sys.exit(f"Error {e.code} de Gemini: {e.message}")
    latencia_ms = (time.perf_counter() - inicio) * 1000

    usage = response.usage_metadata
    return {
        "pregunta": pregunta,
        "modelo": modelo,
        "tokens_in": (usage.prompt_token_count or 0) if usage else 0,
        "tokens_out": (usage.candidates_token_count or 0) if usage else 0,
        "latencia_ms": latencia_ms,
        "texto": response.text,
    }


def medir(funcion, *args, repeticiones: int = REPETICIONES, pausa_s: float = 0) -> dict:
    """Llama a `funcion` varias veces y resume las latencias."""
    resultados = []
    for i in range(repeticiones):
        if i > 0 and pausa_s:
            time.sleep(pausa_s)  # fuera de la medición: no afecta a la latencia
        resultados.append(funcion(*args))

    latencias = [r["latencia_ms"] for r in resultados]
    fila = resultados[-1]  # texto y tokens de la última llamada
    fila["latencia_ms"] = statistics.median(latencias)
    fila["min_ms"] = min(latencias)
    fila["max_ms"] = max(latencias)
    tokens = fila["tokens_out"] or 1  # evita dividir entre 0
    fila["ms_por_token"] = fila["latencia_ms"] / tokens
    return fila


def resumen_texto(texto: str | None, limite: int = 60) -> str:
    """Pone el texto en una sola línea y lo corta a `limite` caracteres."""
    una_linea = " ".join((texto or "").split())
    if len(una_linea) <= limite:
        return una_linea
    return una_linea[: limite - 1] + "…"


def imprimir_tabla(filas: list[dict]) -> None:
    encabezado = (
        f"{'pregunta':<25} | {'modelo':<28} | {'tok_in':>6} | {'tok_out':>7} | "
        f"{'mediana_ms':>10} | {'min':>6} | {'max':>6} | {'ms/tok':>6} | respuesta"
    )
    print(encabezado)
    print("-" * 150)

    for fila in filas:
        print(
            f"{resumen_texto(fila['pregunta'], 25):<25} | "
            f"{fila['modelo']:<28} | "
            f"{fila['tokens_in']:>6} | "
            f"{fila['tokens_out']:>7} | "
            f"{fila['latencia_ms']:>10.0f} | "
            f"{fila['min_ms']:>6.0f} | "
            f"{fila['max_ms']:>6.0f} | "
            f"{fila['ms_por_token']:>6.1f} | "
            f"{resumen_texto(fila['texto'], 40)}"
        )


def main() -> None:
    client = genai.Client()
    filas: list[dict] = []

    with httpx.Client(base_url=OLLAMA_BASE_URL, timeout=120) as http:
        print("Calentando (estas llamadas no cuentan)...")
        calentamiento = preguntar_ollama(http, "Responde solo: ok")
        print(f"  Ollama cargó el modelo en {calentamiento['carga_ms']:.0f} ms")
        preguntar_gemini(client, "Responde solo: ok")

        for pregunta in PREGUNTAS:
            print(f"Midiendo: {resumen_texto(pregunta, 50)}")
            filas.append(medir(preguntar_ollama, http, pregunta))
            time.sleep(PAUSA_GEMINI_S)
            filas.append(
                medir(preguntar_gemini, client, pregunta, pausa_s=PAUSA_GEMINI_S)
            )

    print()
    imprimir_tabla(filas)


if __name__ == "__main__":
    main()
