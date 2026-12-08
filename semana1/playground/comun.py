"""Utilidades compartidas del día 2. (Hecho: no es parte de los ejercicios.)

Clientes, constantes, llamadas base y tablas. Los scripts del día 2 importan de aquí.
"""

import sys
import unicodedata

import httpx
from dotenv import load_dotenv
from google import genai

load_dotenv()

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen3.5:4b"
GEMINI_MODEL = "models/gemini-3.5-flash-lite"
PAUSA_GEMINI_S = 4  # pausa entre llamadas a Gemini para no chocar con el 429


def cliente_ollama() -> httpx.Client:
    return httpx.Client(base_url=OLLAMA_BASE_URL, timeout=180)


def cliente_gemini() -> genai.Client:
    return genai.Client()  # toma GEMINI_API_KEY del entorno


def post_ollama(http: httpx.Client, cuerpo: dict) -> dict:
    """POST a /api/chat con el manejo de errores de siempre. Devuelve el JSON de la respuesta."""
    cuerpo = {"model": OLLAMA_MODEL, "stream": False, "think": False, **cuerpo}
    try:
        r = http.post("/api/chat", json=cuerpo)
        r.raise_for_status()
    except httpx.ConnectError:
        sys.exit("No pude conectar: ¿está corriendo Ollama?")
    except httpx.TimeoutException:
        sys.exit("Ollama tardó demasiado")
    except httpx.HTTPStatusError as e:
        sys.exit(f"Error {e.response.status_code}: {e.response.text}")
    return r.json()


def normalizar(texto: str | None) -> str:
    """Minúsculas, sin tildes, sin puntuación al principio/final. ' Naranja.' → 'naranja'."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFKD", texto or "") if not unicodedata.combining(c)
    )
    return sin_tildes.strip().strip(".,;:!¡¿?\"'*").lower()


def una_linea(texto: str | None, limite: int = 60) -> str:
    plano = " ".join((texto or "").split())
    return plano if len(plano) <= limite else plano[: limite - 1] + "…"


def imprimir_tabla(filas: list[dict], columnas: list[str]) -> None:
    """Imprime una lista de dicts como tabla alineada."""
    anchos = {c: max(len(c), *(len(str(f.get(c, ""))) for f in filas)) for c in columnas}
    print(" | ".join(c.ljust(anchos[c]) for c in columnas))
    print("-+-".join("-" * anchos[c] for c in columnas))
    for f in filas:
        print(" | ".join(str(f.get(c, "")).ljust(anchos[c]) for c in columnas))
