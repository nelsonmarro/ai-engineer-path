"""Día 2 — Ejercicio 2.2: la temperatura en números (con Ollama).

Uso:  uv run temperatura.py
      uv run temperatura.py --repeticiones 20

Hecho: las repeticiones, la normalización, el conteo con Counter y la tabla.
Tuyo:  completar() — enviar el prompt con una temperatura concreta.
"""

import argparse
from collections import Counter

import httpx

from comun import cliente_ollama, imprimir_tabla, normalizar, post_ollama

PROMPT = "Describe en una sola palabra el color del cielo al atardecer:"
TEMPERATURAS = [0, 0.7, 1.5]


def completar(http: httpx.Client, prompt: str, temperatura: float) -> str:
    """TODO 2.2 — Manda `prompt` a Ollama con la `temperatura` indicada y devuelve el texto.

    Usa `post_ollama(http, cuerpo)`: ya añade modelo, stream y think.
    ¿Dónde va la temperatura dentro del cuerpo?
    """
    raise NotImplementedError("TODO 2.2: llamar con temperatura")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeticiones", type=int, default=10)
    args = parser.parse_args()

    filas = []
    with cliente_ollama() as http:
        for t in TEMPERATURAS:
            print(f"Temperatura {t}: ", end="", flush=True)
            respuestas = []
            for _ in range(args.repeticiones):
                respuestas.append(normalizar(completar(http, PROMPT, t)))
                print(".", end="", flush=True)
            print()

            conteo = Counter(respuestas)
            mas_comun, veces = conteo.most_common(1)[0]
            filas.append(
                {
                    "temperatura": t,
                    "distintas": len(conteo),
                    "más frecuente": mas_comun,
                    "veces": f"{veces}/{args.repeticiones}",
                    "todas": ", ".join(f"{r}×{n}" for r, n in conteo.most_common()),
                }
            )

    print(f"\nPrompt: {PROMPT}\n")
    imprimir_tabla(filas, ["temperatura", "distintas", "más frecuente", "veces", "todas"])


if __name__ == "__main__":
    main()
