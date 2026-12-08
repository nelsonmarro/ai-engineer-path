"""Tipos comunes y la interfaz `LLMClient`.

Hecho: los tipos y la validación de la respuesta.
Tuyo: nada en este archivo, pero léelo entero antes del día 2.
"""

from collections.abc import AsyncIterator
from typing import Generic, Literal, Protocol, TypeVar

from pydantic import BaseModel, ValidationError

Rol = Literal["system", "user", "assistant"]
T = TypeVar("T", bound=BaseModel)


class Message(BaseModel):
    role: Rol
    content: str


class ChatResult(BaseModel):
    texto: str
    modelo: str
    tokens_in: int
    tokens_out: int
    latencia_ms: float


class StructuredResult(BaseModel, Generic[T]):
    """Como `ChatResult`, pero con el objeto ya validado (día 2, ejercicio 2.4)."""

    objeto: T
    crudo: str  # el JSON tal como lo devolvió el modelo
    modelo: str
    tokens_in: int
    tokens_out: int
    latencia_ms: float


class RespuestaInvalida(Exception):
    """El modelo respondió, pero su JSON no pasa la validación de Pydantic.

    Lleva dentro el JSON crudo y el error: el día 5 se los reenviarás al modelo.
    """

    def __init__(self, crudo: str, error: ValidationError, tokens_in: int = 0, tokens_out: int = 0):
        super().__init__(str(error))
        self.crudo = crudo
        self.error = error
        self.tokens_in = tokens_in
        self.tokens_out = tokens_out


class ErrorProveedor(Exception):
    """El proveedor no respondió bien (red, timeout, 429, 5xx...)."""


def validar_respuesta(crudo: str, schema: type[T], tokens_in: int = 0, tokens_out: int = 0) -> T:
    """Valida el JSON del modelo contra `schema` o lanza `RespuestaInvalida`."""
    try:
        return schema.model_validate_json(crudo)
    except ValidationError as e:
        raise RespuestaInvalida(crudo, e, tokens_in, tokens_out) from e


class LLMClient(Protocol):
    modelo: str

    async def chat(self, messages: list[Message], temperature: float = 0) -> ChatResult: ...

    def chat_stream(self, messages: list[Message], temperature: float = 0) -> AsyncIterator[str]: ...

    async def chat_structured(
        self, messages: list[Message], schema: type[T], temperature: float = 0
    ) -> StructuredResult[T]: ...
