"""Tests de la lógica del extractor, sin red (día 5, paso 6).

Hecho: el cliente falso, los JSON de ejemplo y un helper para correr código async.
Tuyo:  el cuerpo de los 4 tests. Quita el `pytest.skip` de cada uno cuando lo escribas.
"""

import asyncio
import json

import pytest

from app.extractor import ExtraccionFallida, extraer
from app.factura import Factura
from app.llm.base import Message, StructuredResult, validar_respuesta

# Una factura correcta (caso 1 de evals/casos.jsonl).
FACTURA_OK = {
    "es_factura": True, "emisor": "Ferretería El Clavo S.A.", "identificacion_fiscal": "0991234567001",
    "numero": "001-002-000004512", "fecha": "2026-11-03", "moneda": "USD",
    "items": [
        {"descripcion": "Martillo", "cantidad": 3, "precio_unitario": 12.50},
        {"descripcion": "Tornillos", "cantidad": 10, "precio_unitario": 2.40},
    ],
    "descuento": 0, "subtotal": 61.50, "impuesto": 9.23, "total": 70.73,
}
# La misma, pero con el total mal: debe fallar validar_negocio.
FACTURA_TOTAL_MAL = {**FACTURA_OK, "total": 99.00}
# JSON que ni siquiera tiene la forma correcta.
JSON_ROTO = '{"es_factura": "quizás"}'


class FakeLLMClient:
    """Devuelve, en orden, las respuestas que le pases y guarda lo que recibe.

    `respuestas` es una lista de str (JSON crudo) o dict (se convierte a JSON).
    `recibidos[i]` es la lista de mensajes que recibió en la llamada i.
    """

    modelo = "fake"

    def __init__(self, respuestas: list[str | dict]):
        self._respuestas = [r if isinstance(r, str) else json.dumps(r) for r in respuestas]
        self.recibidos: list[list[Message]] = []

    async def chat_structured(self, messages, schema, temperature: float = 0):
        self.recibidos.append(list(messages))
        crudo = self._respuestas[len(self.recibidos) - 1]
        # Igual que los clientes reales: lanza RespuestaInvalida si no valida.
        objeto = validar_respuesta(crudo, schema, tokens_in=10, tokens_out=5)
        return StructuredResult[schema](
            objeto=objeto, crudo=crudo, modelo=self.modelo, tokens_in=10, tokens_out=5, latencia_ms=1.0
        )


def correr(corrutina):
    """Ejecuta código async dentro de un test normal."""
    return asyncio.run(corrutina)


def test_reintenta_y_se_recupera():
    """1ª respuesta inválida, 2ª válida → devuelve la factura con intentos == 2 y tokens sumados."""
    pytest.skip("TODO día 5")
    cliente = FakeLLMClient([JSON_ROTO, FACTURA_OK])
    ...


def test_falla_tras_max_intentos():
    """Siempre inválida → ExtraccionFallida tras max_intentos llamadas (ni una más)."""
    pytest.skip("TODO día 5")
    ...


def test_el_reintento_incluye_el_error():
    """El último mensaje de la 2ª llamada contiene el texto del error de validación.

    Pista: usa FACTURA_TOTAL_MAL y busca en cliente.recibidos[1][-1].content una palabra
    de tu mensaje de error de validar_negocio.
    """
    pytest.skip("TODO día 5")
    ...


def test_validaciones_de_factura():
    """Factura.model_validate pasa con FACTURA_OK y falla con FACTURA_TOTAL_MAL."""
    pytest.skip("TODO día 5")
    ...


# Para que los imports no se marquen como sin usar mientras los tests están en skip.
_ = (ExtraccionFallida, extraer, Factura)
