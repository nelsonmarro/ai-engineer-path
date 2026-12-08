"""Comparación campo a campo.

TODO día 5 — Pega aquí tu `comparar` del playground (evaluar.py, ejercicio 2.5) y sus
funciones auxiliares. `correr.py` solo necesita `CAMPOS` y `comparar`.
"""

import unicodedata
from decimal import Decimal

CAMPOS = [
    "es_factura", "emisor", "identificacion_fiscal", "numero", "fecha", "moneda",
    "items", "descuento", "subtotal", "impuesto", "total",
]
TOLERANCIA = Decimal("0.01")


def normalizar(texto: str | None) -> str:
    if texto is None:
        return ""
    sin_tildes = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    solo_letras = "".join(c if c.isalnum() else " " for c in sin_tildes.lower())
    return " ".join(solo_letras.split())


def comparar(obtenido: dict, esperado: dict) -> list[str]:
    """Devuelve los campos de CAMPOS que no coinciden."""
    raise NotImplementedError("TODO día 5: pega tu comparar del día 2")
