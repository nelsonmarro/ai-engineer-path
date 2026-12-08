"""Día 2 — Ejercicio 2.3: provocar una alucinación.

Uso:  uv run alucinacion.py

Hecho: el recorrido de preguntas × modelos × modos, la detección de NO_SE, la tabla y el resumen.
Tuyo:
  - la tercera pregunta (un dato de tu empresa que un modelo no puede saber),
  - el SYSTEM_PROMPT del modo "con instrucción",
  - preguntar_ollama y preguntar_gemini: cómo se pasa un system prompt en cada API.
"""

import time

import httpx
from google import genai

from comun import (
    GEMINI_MODEL,
    OLLAMA_MODEL,
    PAUSA_GEMINI_S,
    cliente_gemini,
    cliente_ollama,
    imprimir_tabla,
    post_ollama,
    una_linea,
)

PREGUNTAS = [
    "¿Quién ganó el Premio Ortega de Ingeniería de Software en 2019?",
    "Resume el paper 'Recursive Token Folding for Sparse Transformers' (Méndez y Liu, NeurIPS 2021).",
    "TODO 2.3 — escribe aquí una pregunta sobre un dato interno de tu empresa",
]

# TODO 2.3 — Instrucción para que, si no tiene la información, responda EXACTAMENTE `NO_SE`.
SYSTEM_PROMPT = "TODO"


def preguntar_ollama(http: httpx.Client, pregunta: str, system: str | None) -> str:
    """TODO 2.3 — Pregunta a Ollama (temperatura 0) y devuelve el texto.

    Si `system` no es None, ¿dónde va en la lista de `messages`?
    """
    raise NotImplementedError("TODO 2.3: system prompt en Ollama")


def preguntar_gemini(client: genai.Client, pregunta: str, system: str | None) -> str:
    """TODO 2.3 — Pregunta a Gemini (temperatura 0) y devuelve el texto.

    En Gemini el system prompt NO va en los mensajes: va en la configuración
    (`types.GenerateContentConfig`). Si `system` es None, no lo pongas.
    """
    raise NotImplementedError("TODO 2.3: system prompt en Gemini")


def main() -> None:
    if SYSTEM_PROMPT == "TODO" or any(p.startswith("TODO") for p in PREGUNTAS):
        raise SystemExit("Primero completa SYSTEM_PROMPT y la tercera pregunta (TODO 2.3).")

    client = cliente_gemini()
    filas = []
    with cliente_ollama() as http:
        for i, pregunta in enumerate(PREGUNTAS, 1):
            for modo, system in (("sin instrucción", None), ("con instrucción", SYSTEM_PROMPT)):
                for modelo, preguntar in (("ollama", lambda: preguntar_ollama(http, pregunta, system)),
                                          ("gemini", lambda: preguntar_gemini(client, pregunta, system))):
                    print(f"P{i} · {modelo} · {modo}")
                    respuesta = preguntar()
                    filas.append(
                        {
                            "pregunta": f"P{i}",
                            "modelo": modelo,
                            "modo": modo,
                            "resultado": "NO_SE" if "NO_SE" in respuesta else "inventó o explicó",
                            "respuesta": una_linea(respuesta, 70),
                        }
                    )
                    if modelo == "gemini":
                        time.sleep(PAUSA_GEMINI_S)

    print(f"\nOllama: {OLLAMA_MODEL} · Gemini: {GEMINI_MODEL}\n")
    imprimir_tabla(filas, ["pregunta", "modelo", "modo", "resultado", "respuesta"])

    print("\nResumen (veces que dijo NO_SE de 3 preguntas):")
    for modelo in ("ollama", "gemini"):
        for modo in ("sin instrucción", "con instrucción"):
            n = sum(f["resultado"] == "NO_SE" for f in filas if f["modelo"] == modelo and f["modo"] == modo)
            print(f"  {modelo:<7} {modo:<16} {n}/3")
    print("\nOjo: 'inventó o explicó' no siempre es alucinación. Lee las respuestas: "
          "¿alguna dijo que no sabía, pero con otras palabras?")


if __name__ == "__main__":
    main()
