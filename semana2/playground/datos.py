"""Utilidades compartidas: carga de casos, texto, tablas y resultados. (Hecho.)"""

import json
import time
import unicodedata
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).parent
CASOS = RAIZ.parent / "datos" / "facturas.jsonl"
RESULTADOS = RAIZ / "resultados"


def cargar_casos(ruta: Path = CASOS, ids: list[int] | None = None) -> list[dict]:
    """Lee el JSONL de casos. Cada caso: {"id", "texto", "esperado"}."""
    with ruta.open(encoding="utf-8") as f:
        casos = [json.loads(linea) for linea in f if linea.strip()]
    if ids:
        casos = [c for c in casos if c["id"] in ids]
    return casos


def normalizar(texto: str | None) -> str:
    """Minúsculas, sin tildes ni puntuación ni espacios repetidos. 'Cía. Ltda.' → 'cia ltda'."""
    if texto is None:
        return ""
    sin_tildes = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    solo_letras = "".join(c if c.isalnum() else " " for c in sin_tildes.lower())
    return " ".join(solo_letras.split())


def una_linea(texto: str | None, limite: int = 60) -> str:
    plano = " ".join((texto or "").split())
    return plano if len(plano) <= limite else plano[: limite - 1] + "…"


def imprimir_tabla(filas: list[dict], columnas: list[str]) -> None:
    """Imprime una lista de dicts como tabla de texto alineada."""
    anchos = {c: max(len(c), *(len(str(f.get(c, ""))) for f in filas)) for c in columnas}
    print(" | ".join(c.ljust(anchos[c]) for c in columnas))
    print("-+-".join("-" * anchos[c] for c in columnas))
    for f in filas:
        print(" | ".join(str(f.get(c, "")).ljust(anchos[c]) for c in columnas))


def guardar_corrida(nombre: str, filas: list[dict]) -> Path:
    """Guarda una corrida en resultados/AAAA-MM-DD-HHMMSS-<nombre>.jsonl y devuelve la ruta."""
    RESULTADOS.mkdir(exist_ok=True)
    seguro = "".join(c if c.isalnum() or c in "-_." else "_" for c in nombre)
    ruta = RESULTADOS / f"{datetime.now():%Y-%m-%d-%H%M%S}-{seguro}.jsonl"
    with ruta.open("w", encoding="utf-8") as f:
        for fila in filas:
            f.write(json.dumps(fila, ensure_ascii=False, default=str) + "\n")
    return ruta


class Cronometro:
    """`with Cronometro() as c: ...` y luego `c.ms`."""

    def __enter__(self):
        self._inicio = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.ms = (time.perf_counter() - self._inicio) * 1000
