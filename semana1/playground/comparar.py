"""Día 1 — Comparar Ollama y Gemini. Día 3 (ejercicio 3.2): con tipos y costo.

Uso:  uv run comparar.py

Día 3 — Hecho: `medir()` devuelve una `Medicion` y la tabla tiene la columna de costo.
Tuyo:  que `preguntar_ollama` y `preguntar_gemini` devuelvan un `ResultadoLLM` (TODO 3.2).
"""

import statistics
import sys
import time

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from modelos import Medicion, ResultadoLLM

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


# TODO 3.2 — Cambia el tipo de retorno de `dict` a `ResultadoLLM`.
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
    # TODO 3.2 — Devuelve un ResultadoLLM(...) en lugar de este dict. Mismos datos, con nombre.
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


# TODO 3.2 — Cambia el tipo de retorno de `dict` a `ResultadoLLM`.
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
    # TODO 3.2 — Devuelve un ResultadoLLM(...) en lugar de este dict.
    return {
        "pregunta": pregunta,
        "modelo": modelo,
        "tokens_in": (usage.prompt_token_count or 0) if usage else 0,
        "tokens_out": (usage.candidates_token_count or 0) if usage else 0,
        "latencia_ms": latencia_ms,
        "texto": response.text,
    }


def medir(funcion, *args, repeticiones: int = REPETICIONES, pausa_s: float = 0) -> Medicion:
    """Llama a `funcion` varias veces y resume las latencias. (Hecho.)"""
    resultados: list[ResultadoLLM] = []
    for i in range(repeticiones):
        if i > 0 and pausa_s:
            time.sleep(pausa_s)  # fuera de la medición: no afecta a la latencia
        resultados.append(funcion(*args))

    latencias = [r.latencia_ms for r in resultados]
    return Medicion(
        resultado=resultados[-1],  # texto y tokens de la última llamada
        mediana_ms=statistics.median(latencias),
        min_ms=min(latencias),
        max_ms=max(latencias),
    )


def resumen_texto(texto: str | None, limite: int = 60) -> str:
    """Pone el texto en una sola línea y lo corta a `limite` caracteres."""
    una_linea = " ".join((texto or "").split())
    if len(una_linea) <= limite:
        return una_linea
    return una_linea[: limite - 1] + "…"


def imprimir_tabla(filas: list[Medicion]) -> None:
    """(Hecho.) La columna `costo_usd` usa tu `costo_usd` de modelos.py."""
    encabezado = (
        f"{'pregunta':<25} | {'modelo':<28} | {'tok_in':>6} | {'tok_out':>7} | "
        f"{'mediana_ms':>10} | {'min':>6} | {'max':>6} | {'ms/tok':>6} | {'costo_usd':>10} | respuesta"
    )
    print(encabezado)
    print("-" * 163)

    for m in filas:
        r = m.resultado
        print(
            f"{resumen_texto(r.pregunta, 25):<25} | "
            f"{r.modelo:<28} | "
            f"{r.tokens_in:>6} | "
            f"{r.tokens_out:>7} | "
            f"{m.mediana_ms:>10.0f} | "
            f"{m.min_ms:>6.0f} | "
            f"{m.max_ms:>6.0f} | "
            f"{m.ms_por_token:>6.1f} | "
            f"{m.costo_usd:>10.6f} | "
            f"{resumen_texto(r.texto, 40)}"
        )

    total = sum(m.costo_usd for m in filas)
    print(f"\nCosto de esta tabla (una llamada por fila): {total:.6f} USD")
    print(f"Proyección a 10.000 llamadas como estas: {total / len(filas) * 10_000:.2f} USD")


def main() -> None:
    client = genai.Client()
    filas: list[Medicion] = []

    with httpx.Client(base_url=OLLAMA_BASE_URL, timeout=120) as http:
        print("Calentando (estas llamadas no cuentan)...")
        calentamiento = preguntar_ollama(http, "Responde solo: ok")
        print(f"  Ollama cargó el modelo en {calentamiento.carga_ms:.0f} ms")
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
