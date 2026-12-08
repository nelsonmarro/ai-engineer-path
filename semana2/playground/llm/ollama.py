"""Cliente de Ollama.

Hecho: `chat` (es tu código de la semana 1, en async) y el manejo de errores HTTP.
Tuyo:  `chat_stream` (ejercicio 1.4) y `chat_structured` (ejercicio 2.3).
"""

import time
from collections.abc import AsyncIterator

import httpx

from config import settings
from llm.base import ChatResult, ErrorProveedor, Message, StructuredResult, T, validar_respuesta


class OllamaClient:
    def __init__(self, modelo: str | None = None, url: str | None = None):
        self.modelo = modelo or settings.ollama_model
        self._http = httpx.AsyncClient(base_url=url or settings.ollama_url, timeout=180)

    def _cuerpo(self, messages: list[Message], temperature: float, stream: bool) -> dict:
        # En Ollama el system prompt es un mensaje más de la lista: no hay que traducir roles.
        return {
            "model": self.modelo,
            "messages": [m.model_dump() for m in messages],
            "stream": stream,
            "think": False,
            "options": {"temperature": temperature},
        }

    async def _post(self, cuerpo: dict) -> dict:
        try:
            r = await self._http.post("/api/chat", json=cuerpo)
            r.raise_for_status()
        except httpx.ConnectError as e:
            raise ErrorProveedor("No pude conectar: ¿está corriendo Ollama?") from e
        except httpx.TimeoutException as e:
            raise ErrorProveedor("Ollama tardó demasiado") from e
        except httpx.HTTPStatusError as e:
            raise ErrorProveedor(f"Ollama respondió {e.response.status_code}: {e.response.text}") from e
        return r.json()

    async def chat(self, messages: list[Message], temperature: float = 0) -> ChatResult:
        inicio = time.perf_counter()
        datos = await self._post(self._cuerpo(messages, temperature, stream=False))
        return ChatResult(
            texto=datos["message"]["content"],
            modelo=self.modelo,
            tokens_in=datos.get("prompt_eval_count", 0),
            tokens_out=datos.get("eval_count", 0),
            latencia_ms=(time.perf_counter() - inicio) * 1000,
        )

    async def chat_stream(self, messages: list[Message], temperature: float = 0) -> AsyncIterator[str]:
        cuerpo = self._cuerpo(messages, temperature, stream=True)
        # TODO 1.4 — Devuelve (yield) cada fragmento de texto según llega.
        #   - Abre la petición en modo streaming con `self._http.stream("POST", "/api/chat", json=cuerpo)`.
        #   - Llega una línea JSON por fragmento: recórrelas con `aiter_lines()`.
        #   - ¿Dónde está el texto de cada línea? ¿Qué trae la última (`"done": true`)?
        raise NotImplementedError("TODO 1.4: streaming en Ollama")
        yield  # (esta línea solo existe para que Python trate la función como generador)

    async def chat_structured(
        self, messages: list[Message], schema: type[T], temperature: float = 0
    ) -> StructuredResult[T]:
        inicio = time.perf_counter()
        cuerpo = self._cuerpo(messages, temperature, stream=False)

        # TODO 2.3 — Pide a Ollama que respete el JSON Schema de `schema`.
        #   Una sola línea: ¿qué campo del cuerpo restringe el formato y qué valor le pasas?
        raise NotImplementedError("TODO 2.3: salida estructurada en Ollama")

        datos = await self._post(cuerpo)
        crudo = datos["message"]["content"]
        tokens_in, tokens_out = datos.get("prompt_eval_count", 0), datos.get("eval_count", 0)
        objeto = validar_respuesta(crudo, schema, tokens_in, tokens_out)
        return StructuredResult[schema](
            objeto=objeto,
            crudo=crudo,
            modelo=self.modelo,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            latencia_ms=(time.perf_counter() - inicio) * 1000,
        )
