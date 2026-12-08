import httpx
import sys

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:4b"


def preguntar(pregunta: str) -> dict:
    cuerpo = {
        "model": MODEL,
        "messages": [{"role": "user", "content": pregunta}],
        "stream": False,
        "think": False,
    }

    try:
        r = httpx.post(OLLAMA_URL, json=cuerpo, timeout=120)
        r.raise_for_status()
        return r.json()
    except httpx.ConnectError:
        sys.exit("No pude conectar: ¿está corriendo Ollama?")
    except httpx.TimeoutException:
        sys.exit("Tardo demasiado")
    except httpx.HTTPStatusError as e:
        sys.exit(f"Error {e.response.status_code}: {e.response.text}")


def main():
    datos = preguntar("¿Qué es un token en un LLM? Responde en dos frases.")

    texto = datos["message"]["content"]
    tokens_entrada = datos["prompt_eval_count"]
    tokens_salida = datos["eval_count"]
    total_ms = datos["total_duration"] / 1_000_000

    print(f"Respuesta:\n{texto}\n")
    print(f"Tokens de entrada: {tokens_entrada}")
    print(f"Tokens de salida:  {tokens_salida}")
    print(f"Tiempo total:      {total_ms:.0f} ms")


if __name__ == "__main__":
    main()
