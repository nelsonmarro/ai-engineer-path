"""Esquema Factura del extractor.

TODO día 5 — Reemplaza TODO este archivo por tu `playground/schemas.py` TERMINADO
(con descripciones y validar_negocio). Lo de abajo es la versión sin terminar, solo para que importe.
"""
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, model_validator


class Item(BaseModel):
    descripcion: str
    cantidad: Decimal
    precio_unitario: Decimal


class Factura(BaseModel):
    # TODO 2.1 — Añade Field(description="...") a los campos donde haya ambigüedad.
    #   Pistas de dónde: ¿qué fecha?, ¿qué es "subtotal" si hay descuento?, ¿qué pasa si no es factura?
    es_factura: bool
    emisor: str | None = None
    identificacion_fiscal: str | None = None
    numero: str | None = None
    fecha: date | None = None
    moneda: str | None = None  # TODO 2.1 — exige 3 letras mayúsculas (Field(pattern=...))
    items: list[Item] = []
    descuento: Decimal | None = None
    subtotal: Decimal | None = None
    impuesto: Decimal | None = None
    total: Decimal | None = None

    @model_validator(mode="after")
    def validar_negocio(self) -> "Factura":
        """TODO 2.1 — Reglas entre campos. Lanza ValueError con mensajes claros.

        Si NO es factura, no hay nada que validar.
        Si es factura:
          - emisor, fecha y total son obligatorios,
          - subtotal ≈ Σ(cantidad × precio_unitario) − descuento   (tolerancia 0.01),
          - total ≈ subtotal + impuesto                            (tolerancia 0.01).

        Ejemplo de buen mensaje: "subtotal 61.50 no coincide con la suma de items menos descuento (60.00)".
        El día 5 este texto se le reenvía al modelo para que se corrija.
        """
        return self


# TODO 4.5 — Crea FacturaConRazonamiento: los mismos campos que Factura más
# `razonamiento: str` como PRIMER campo. Ojo: si heredas de Factura, ¿en qué
# orden quedan los campos en model_json_schema()? Compruébalo antes de usarlo.
