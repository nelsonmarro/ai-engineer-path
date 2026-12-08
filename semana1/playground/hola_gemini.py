import sys
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

PREGUNTA = "¿Qué es un token en un LLM? Responde en dos frases."


def listar_modelos_flash(client: genai.Client) -> list[str]:
    """Devuelve los nombres de los modelos Flash que pueden generar texto."""
    nombres = []
    for model in client.models.list():
        if "flash" in model.name and "generateContent" in model.supported_actions:
            nombres.append(model.name)
    return nombres


def preguntar(client: genai.Client, modelo: str, pregunta: str):
    inicio = time.perf_counter()
    client = genai.Client()

    try:
        response = client.models.generate_content(
            model=modelo,
            contents=pregunta,
        )
    except errors.APIError as e:
        sys.exit(f"Error {e.code} de Gemini: {e.message}")

    latencia_ms = (time.perf_counter() - inicio) * 1000
    return response, latencia_ms


def main() -> None:
    client = genai.Client()  # toma GEMINI_API_KEY del entorno

    flash = listar_modelos_flash(client)
    print("Modelos Flash disponibles:")
    for nombre in flash:
        print(f"  - {nombre}")

    modelo = flash[7]

    respuesta, latencia_ms = preguntar(client, modelo, PREGUNTA)

    usage = respuesta.usage_metadata

    tokens_entrada = usage.prompt_token_count if usage else 0
    tokens_salida = usage.candidates_token_count if usage else 0
    texto = respuesta.text

    print(f"\nmodelo: {modelo}")
    print(f"respuesta:\n{texto}\n")
    print(f"tokens de entrada: {tokens_entrada}")
    print(f"tokens de salida:  {tokens_salida}")
    print(f"tiempo total:      {latencia_ms:.0f} ms")


if __name__ == "__main__":
    main()
