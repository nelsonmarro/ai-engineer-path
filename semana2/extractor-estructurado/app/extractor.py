"""Extracción con reintentos (día 5, paso 2).

Hecho: los tipos de resultado y de error, y la carga del prompt.
Tuyo:  `formatear_errores` y `extraer`.
"""

from pathlib import Path

from pydantic import BaseModel, ValidationError

from app.factura import Factura
from app.llm.base import LLMClient, Message, RespuestaInvalida

PROMPT = (Path(__file__).parent / "prompts" / "extraer.txt").read_text(encoding="utf-8")


class ResultadoExtraccion(BaseModel):
    factura: Factura
    intentos: int
    tokens_in: int  # suma de TODOS los intentos
    tokens_out: int
    latencia_ms: float  # suma de TODOS los intentos


class ExtraccionFallida(Exception):
    """El modelo no logró una Factura válida tras `intentos` intentos."""

    def __init__(self, errores: str, intentos: int, tokens_in: int, tokens_out: int):
        super().__init__(errores)
        self.errores = errores
        self.intentos = intentos
        self.tokens_in = tokens_in
        self.tokens_out = tokens_out


def formatear_errores(error: ValidationError) -> str:
    """Convierte un ValidationError en líneas cortas que un modelo entienda.

    TODO día 5 — Usa error.errors(): cada error trae `loc` (dónde) y `msg` (qué).
    Ejemplo de salida:
        - total: Value error, el total 72.00 no coincide con subtotal + impuesto (70.73)
        - fecha: Input should be a valid date
    """
    raise NotImplementedError("TODO día 5: formatear_errores")


async def extraer(texto: str, cliente: LLMClient, max_intentos: int = 3) -> ResultadoExtraccion:
    """Extrae una Factura de `texto`, reintentando con el error de validación.

    TODO día 5:
      1. historial = [Message(role="user", content=PROMPT.format(texto=texto))]
      2. Hasta max_intentos veces:
           - await cliente.chat_structured(historial, Factura)
           - si funciona → devuelve ResultadoExtraccion (tokens y latencia ACUMULADOS).
           - si lanza RespuestaInvalida `e`:
               · acumula e.tokens_in / e.tokens_out,
               · añade al historial lo que respondió el modelo (e.crudo) con rol "assistant",
               · añade un mensaje "user" que diga que no valida e incluya formatear_errores(e.error)
                 y pida corregirlo.
      3. Si se agotan los intentos → raise ExtraccionFallida(...) con los errores del ÚLTIMO intento.
    No captures ErrorProveedor aquí: un fallo de red no se arregla reenviando el error al modelo.
    """
    raise NotImplementedError("TODO día 5: extraer")


__all__ = ["ExtraccionFallida", "Message", "RespuestaInvalida", "ResultadoExtraccion", "extraer", "formatear_errores"]
