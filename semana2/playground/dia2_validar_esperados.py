"""Día 2 — Comprueba el ejercicio 2.1. (Hecho: no hay nada que escribir aquí.)

1. Los 10 `esperado` de facturas.jsonl deben validar.
2. Cada mutación (un dato roto a propósito) debe FALLAR con un mensaje claro.

Uso:  uv run dia2_validar_esperados.py
"""

import copy

from pydantic import ValidationError

from datos import cargar_casos
from schemas import Factura

MUTACIONES = [
    ("total no cuadra", lambda e: e.update(total=e["total"] + 1)),
    ("subtotal no cuadra con items", lambda e: e.update(subtotal=e["subtotal"] + 5)),
    ("falta el emisor", lambda e: e.update(emisor=None)),
    ("moneda en minúsculas", lambda e: e.update(moneda="usd")),
]


def main() -> None:
    casos = cargar_casos()
    ok = 0
    for caso in casos:
        try:
            Factura.model_validate(caso["esperado"])
            ok += 1
        except ValidationError as e:
            print(f"✗ caso {caso['id']} debería validar y no valida:\n{e}\n")
    print(f"Esperados válidos: {ok}/{len(casos)}\n")

    base = next(c["esperado"] for c in casos if c["esperado"]["es_factura"])
    detectadas = 0
    for nombre, mutar in MUTACIONES:
        roto = copy.deepcopy(base)
        mutar(roto)
        try:
            Factura.model_validate(roto)
            print(f"✗ no detectó: {nombre}")
        except ValidationError as e:
            detectadas += 1
            mensajes = "; ".join(err["msg"] for err in e.errors())
            print(f"✓ {nombre} → {mensajes}")
    print(f"\nMutaciones detectadas: {detectadas}/{len(MUTACIONES)}")


if __name__ == "__main__":
    main()
