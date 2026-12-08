"""Cliente de Gemini (SDK oficial `google-genai`).

Hecho: `chat`, la traducción de mensajes al formato de Gemini y el manejo de errores.
Tuyo:  `chat_stream` (ejercicio 1.4) y `chat_structured` (ejercicio 2.2).
"""

import time
from collections.abc import AsyncIterator

from google import genai
from google.genai import errors, types

from config import settings
from llm.base import ChatResult, ErrorProveedor, Message, StructuredResult, T, validar_respuesta


def a_formato_gemini(messages: list[Message]) -> tuple[str | None, list[types.Content]]:
    """Separa el system prompt y traduce los roles (en Gemini el asistente se llama `model`)."""
    system = "\n\n".join(m.content for m in messages if m.role == "system") or None
    contents = [
        types.Content(
            role="model" if m.role == "assistant" else "user",
            parts=[types.Part.from_text(text=m.content)],
        )
        for m in messages
        if m.role != "system"
    ]
    return system, contents


def tokens(response: types.GenerateContentResponse) -> tuple[int, int]:
    usage = response.usage_metadata
    if not usage:
        return 0, 0
    return usage.prompt_token_count or 0, usage.candidates_token_count or 0


class GeminiClient:
    def __init__(self, modelo: str | None = None):
        self.modelo = modelo or settings.gemini_model
        # Si GEMINI_API_KEY está vacía, el SDK la busca en el entorno.
        self._client = genai.Client(api_key=settings.gemini_api_key or None)

    async def _generar(self, contents, config: types.GenerateContentConfig) -> types.GenerateContentResponse:
        try:
            return await self._client.aio.models.generate_content(model=self.modelo, contents=contents, config=config)
        except errors.APIError as e:
            raise ErrorProveedor(f"Gemini respondió {e.code}: {e.message}") from e

    async def chat(self, messages: list[Message], temperature: float = 0) -> ChatResult:
        system, contents = a_formato_gemini(messages)
        config = types.GenerateContentConfig(system_instruction=system, temperature=temperature)

        inicio = time.perf_counter()
        response = await self._generar(contents, config)
        tokens_in, tokens_out = tokens(response)
        return ChatResult(
            texto=response.text or "",
            modelo=self.modelo,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            latencia_ms=(time.perf_counter() - inicio) * 1000,
        )

    async def chat_stream(self, messages: list[Message], temperature: float = 0) -> AsyncIterator[str]:
        system, contents = a_formato_gemini(messages)
        config = types.GenerateContentConfig(system_instruction=system, temperature=temperature)
        # TODO 1.4 — Devuelve (yield) cada fragmento de texto según llega.
        #   Busca en `self._client.aio.models` la variante "stream" de generate_content
        #   y recórrela con `async for`. ¿Qué atributo de cada chunk tiene el texto?
        raise NotImplementedError("TODO 1.4: streaming en Gemini")
        yield  # (esta línea solo existe para que Python trate la función como generador)

    async def chat_structured(
        self, messages: list[Message], schema: type[T], temperature: float = 0
    ) -> StructuredResult[T]:
        system, contents = a_formato_gemini(messages)

        # TODO 2.2 — Construye la configuración para que Gemini devuelva JSON que cumpla `schema`.
        #   - ¿Qué *mime type* de respuesta hace falta?
        #   - ¿En qué campo de GenerateContentConfig va el JSON Schema? (`schema.model_json_schema()`)
        #   Mira la guía oficial de Structured output: los nombres de los campos han cambiado entre versiones.
        config = types.GenerateContentConfig(system_instruction=system, temperature=temperature)
        raise NotImplementedError("TODO 2.2: salida estructurada en Gemini")

        inicio = time.perf_counter()
        response = await self._generar(contents, config)
        crudo = response.text or ""
        tokens_in, tokens_out = tokens(response)
        objeto = validar_respuesta(crudo, schema, tokens_in, tokens_out)
        return StructuredResult[schema](
            objeto=objeto,
            crudo=crudo,
            modelo=self.modelo,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            latencia_ms=(time.perf_counter() - inicio) * 1000,
        )
