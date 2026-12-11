"""Día 3 — Ejercicio 3.3: llamadas en paralelo con asyncio.

Uso:  uv run paralelo.py
      uv run paralelo.py --preguntas 3        # si Gemini te da 429

Hecho: las preguntas, los clientes asíncronos, el cronómetro, las pausas entre fases
       y la tabla final con los 4 tiempos.
Tuyo:  las dos llamadas asíncronas y las dos estrategias (secuencial y en paralelo).
"""

import argparse
import asyncio
import time
from collections.abc import Awaitable, Callable
from functools import partial

import httpx
from google import genai

from comun import GEMINI_MODEL, OLLAMA_BASE_URL, OLLAMA_MODEL, PAUSA_GEMINI_S, cliente_gemini, imprimir_tabla

PREGUNTAS = [
    "¿Qué es un token en un modelo de lenguaje? Responde en una frase.",
    "¿Qué hace la temperatura en un LLM? Responde en una frase.",
    "¿Qué es una alucinación en IA? Responde en una frase.",
    "¿Para qué sirve un system prompt? Responde en una frase.",
    "¿Qué es el formato JSONL? Responde en una frase.",
]

# Una función que recibe una pregunta y, al hacerle `await`, devuelve el texto de la respuesta.
Preguntador = Callable[[str], Awaitable[str]]


async def preguntar_ollama_async(http: httpx.AsyncClient, pregunta: str) -> str:
    """TODO 3.3 — Igual que tus llamadas a Ollama de días anteriores, pero asíncrona.

    Diferencias con la versión síncrona:
      - `http` es un httpx.AsyncClient: sus métodos se esperan con `await`.
      - El cuerpo es el de siempre (model=OLLAMA_MODEL, messages, stream=False, think=False,
        temperature 0). Devuelve el texto de la respuesta.
    """
    raise NotImplementedError("TODO 3.3: Ollama asíncrono")


async def preguntar_gemini_async(client: genai.Client, pregunta: str) -> str:
    """TODO 3.3 — Gemini asíncrono.

    El SDK tiene una versión asíncrona de cada método en `client.aio`.
    Mismo generate_content de siempre (model=GEMINI_MODEL), pero desde ahí y con `await`.
    Devuelve el texto (cuidado con el `None`).
    """
    raise NotImplementedError("TODO 3.3: Gemini asíncrono")


async def secuencial(preguntar: Preguntador, preguntas: list[str]) -> list[str]:
    """TODO 3.3 — Una pregunta detrás de otra: no empiezas la siguiente hasta tener la anterior.

    Un bucle `for` con `await` dentro. Devuelve las respuestas en orden.
    """
    raise NotImplementedError("TODO 3.3: secuencial")


async def en_paralelo(preguntar: Preguntador, preguntas: list[str]) -> list[str]:
    """TODO 3.3 — Todas a la vez.

    1. Crea una corrutina por pregunta (llamar a `preguntar(p)` SIN await la crea, pero no la espera).
    2. Espéralas todas juntas con `asyncio.gather(...)`. ¿Por qué hace falta el `*`?
    Devuelve las respuestas en el mismo orden que las preguntas (gather lo garantiza).
    """
    raise NotImplementedError("TODO 3.3: en paralelo")


# ---------------------------------------------------------------------------
# Medición (hecho)
# ---------------------------------------------------------------------------


async def cronometrar(nombre: str, estrategia, preguntar: Preguntador, preguntas: list[str]) -> dict:
    print(f"  {nombre}...", end=" ", flush=True)
    inicio = time.perf_counter()
    try:
        respuestas = await estrategia(preguntar, preguntas)
        error = ""
    except Exception as e:  # p. ej. un 429 de Gemini: lo mostramos en la tabla en vez de caernos
        respuestas, error = [], f"{type(e).__name__}: {e}"[:80]
    segundos = time.perf_counter() - inicio
    print(f"{segundos:.1f} s")
    return {"modo": nombre, "segundos": f"{segundos:.1f}", "respuestas": len(respuestas), "error": error}


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preguntas", type=int, default=len(PREGUNTAS))
    args = parser.parse_args()
    preguntas = PREGUNTAS[: args.preguntas]

    filas = []
    async with httpx.AsyncClient(base_url=OLLAMA_BASE_URL, timeout=300) as http:
        ollama = partial(preguntar_ollama_async, http)
        print(f"Ollama ({OLLAMA_MODEL}) — calentando el modelo...")
        await ollama("Responde solo: ok")  # para no medir la carga del modelo
        filas.append(await cronometrar("Ollama secuencial", secuencial, ollama, preguntas))
        filas.append(await cronometrar("Ollama en paralelo", en_paralelo, ollama, preguntas))

    gemini = partial(preguntar_gemini_async, cliente_gemini())
    print(f"\nGemini ({GEMINI_MODEL})")
    filas.append(await cronometrar("Gemini secuencial", secuencial, gemini, preguntas))
    await asyncio.sleep(PAUSA_GEMINI_S * 3)  # respiro para el límite por minuto
    filas.append(await cronometrar("Gemini en paralelo", en_paralelo, gemini, preguntas))

    print(f"\n{len(preguntas)} preguntas por modo\n")
    imprimir_tabla(filas, ["modo", "segundos", "respuestas", "error"])

    t = {f["modo"]: float(f["segundos"]) for f in filas if not f["error"]}
    for modelo in ("Ollama", "Gemini"):
        sec, par = t.get(f"{modelo} secuencial"), t.get(f"{modelo} en paralelo")
        if sec and par:
            print(f"{modelo}: en paralelo fue {sec / par:.1f}× más rápido")


if __name__ == "__main__":
    asyncio.run(main())
