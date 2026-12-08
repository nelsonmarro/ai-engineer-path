"""Día 2 — Ejercicio 2.1: ¿cuánto cuesta cada idioma?

Uso:  uv run tokens.py

Hecho: los 6 textos, el conteo de palabras y caracteres, la proporción y la tabla.
Tuyo:  contar_tokens_gemini y contar_tokens_ollama.
"""

import time

import httpx
from google import genai

from comun import (
    GEMINI_MODEL,
    PAUSA_GEMINI_S,
    cliente_gemini,
    cliente_ollama,
    imprimir_tabla,
    post_ollama,
)

TEXTOS = {
    "español": (
        "Los modelos de lenguaje no leen palabras completas, sino fragmentos llamados tokens. "
        "Cada fragmento se convierte en un número y el modelo aprende qué número suele venir "
        "después de otro. Por eso el costo de usar una API depende de cuántos tokens envías "
        "y recibes, y no del número de palabras que escribes en tu mensaje."
    ),
    "inglés": (
        "Language models do not read whole words, but fragments called tokens. "
        "Each fragment is turned into a number and the model learns which number usually comes "
        "after another. That is why the cost of using an API depends on how many tokens you send "
        "and receive, and not on the number of words you write in your message."
    ),
    "python": """def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("n debe ser positivo")
    resultado = 1
    for i in range(2, n + 1):
        resultado *= i
    return resultado

if __name__ == "__main__":
    print(factorial(10))""",
    "go": """func Factorial(n int) (int, error) {
	if n < 0 {
		return 0, errors.New("n debe ser positivo")
	}
	resultado := 1
	for i := 2; i <= n; i++ {
		resultado *= i
	}
	return resultado, nil
}""",
    "emojis": "¡Hoy terminé el día 2! 🎉🚀 Mañana sigo con Python 🐍💪 y luego FastAPI ⚡",
    "número": "3.14159265358979323846",
}


def contar_tokens_gemini(client: genai.Client, texto: str) -> int:
    """TODO 2.1 — Cuenta los tokens de `texto` en Gemini SIN generar respuesta.

    Busca en `client.models` un método para contar tokens. ¿Qué atributo de su
    resultado tiene el total?
    """
    raise NotImplementedError("TODO 2.1: contar tokens en Gemini")


def contar_tokens_ollama(http: httpx.Client, texto: str) -> int:
    """TODO 2.1 — Ollama no tiene un endpoint para contar tokens.

    Truco: manda el texto con `post_ollama(http, cuerpo)` pidiendo una respuesta mínima
    y lee el campo de la respuesta que cuenta los tokens de ENTRADA.
    - ¿Qué va en `messages`?
    - ¿Cómo limitas la respuesta a muy pocos tokens? (busca `num_predict` en `options`)
    Recuerda: ese número incluye la plantilla de chat, así que sirve para comparar, no como valor absoluto.
    """
    raise NotImplementedError("TODO 2.1: contar tokens en Ollama")


def main() -> None:
    client = cliente_gemini()
    filas = []
    with cliente_ollama() as http:
        for nombre, texto in TEXTOS.items():
            print(f"Contando: {nombre}")
            palabras = len(texto.split())
            tok_gemini = contar_tokens_gemini(client, texto)
            tok_ollama = contar_tokens_ollama(http, texto)
            filas.append(
                {
                    "texto": nombre,
                    "palabras": palabras,
                    "caracteres": len(texto),
                    "tok_gemini": tok_gemini,
                    "tok_ollama": tok_ollama,
                    "gemini/palabra": f"{tok_gemini / palabras:.2f}",
                    "ollama/palabra": f"{tok_ollama / palabras:.2f}",
                }
            )
            time.sleep(PAUSA_GEMINI_S)

    print(f"\nGemini: {GEMINI_MODEL}\n")
    imprimir_tabla(
        filas,
        ["texto", "palabras", "caracteres", "tok_gemini", "tok_ollama", "gemini/palabra", "ollama/palabra"],
    )

    es = next(f for f in filas if f["texto"] == "español")
    en = next(f for f in filas if f["texto"] == "inglés")
    for modelo in ("gemini", "ollama"):
        extra = es[f"tok_{modelo}"] / en[f"tok_{modelo}"] - 1
        print(f"\n{modelo}: el español cuesta {extra:+.0%} tokens frente al inglés")


if __name__ == "__main__":
    main()
