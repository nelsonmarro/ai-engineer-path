"""Fábrica de clientes. (Hecho.)"""

from config import Proveedor
from llm.base import (
    ChatResult,
    ErrorProveedor,
    LLMClient,
    Message,
    RespuestaInvalida,
    StructuredResult,
)


def crear_cliente(proveedor: Proveedor, modelo: str | None = None) -> LLMClient:
    if proveedor == "ollama":
        from llm.ollama import OllamaClient

        return OllamaClient(modelo)
    if proveedor == "gemini":
        from llm.gemini import GeminiClient

        return GeminiClient(modelo)
    raise ValueError(f"Proveedor desconocido: {proveedor}")


__all__ = [
    "ChatResult",
    "ErrorProveedor",
    "LLMClient",
    "Message",
    "RespuestaInvalida",
    "StructuredResult",
    "crear_cliente",
]
