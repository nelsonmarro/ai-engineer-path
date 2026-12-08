# Día 1 — Mensajes, system prompts y streaming

**Meta del día:** entender que una API de chat **no tiene memoria**, controlar el comportamiento con el system prompt, recibir la respuesta token a token y descubrir por qué pedir JSON "por favor" no basta.

**Tiempo:** ~2 h · **Curso (~60 min):** [Claude Academy](https://academy.claude.com) → *Building with the Claude API*: introducción, modelos de Claude y acceso a la API (API key, peticiones, conversaciones de varios turnos, system prompts, temperatura, streaming, datos estructurados).

**Referencia para Gemini:** [Text generation](https://ai.google.dev/gemini-api/docs/text-generation) (system instructions, chat, streaming).

---

## Ejercicio 1.1 — Playground de la semana (5 min)

**Qué hacer:** el playground ya existe con el código de partida. Prepáralo y comprueba que los dos modelos responden:

```bash
cd semana2/playground
cp .env.example .env        # pon tu GEMINI_API_KEY y revisa los nombres de modelo
uv sync
uv run dia1_hola.py
```

Luego lee [playground/README.md](playground/README.md) (qué está hecho y qué te toca) y `llm/base.py`.

**Noción:** `llm/` trae `OllamaClient` y `GeminiClient` con `chat()` ya escrito: es tu código de la semana 1, pasado a async y detrás de la interfaz `LLMClient`. Esta semana vas a **ampliar** esa interfaz con `chat_stream` y `chat_structured`. El día 5 subirás todo a `fastapi-llm-template`, así que si la plantilla aún no está en GitHub, termínala antes de ese día.

**Listo cuando:** `dia1_hola.py` imprime ✓ para Ollama y para Gemini.

---

## Ejercicio 1.2 — `dia1_chat.py`: conversación con historial (20 min)

**Qué hacer:** completa `turno()` en `dia1_chat.py` (el bucle del chat ya está hecho). El chat repite: lee lo que escribes, se lo manda al modelo, imprime la respuesta. Escribe `salir` para terminar. Prueba: dile tu nombre en el primer turno y pregúntaselo en el tercero.

**Noción:** el modelo **no recuerda nada entre llamadas**. La "memoria" de una conversación es una lista de mensajes que **tú** guardas y reenvías completa en cada turno, con los roles alternando `user` / `assistant`. Consecuencia directa: cada turno cuesta más tokens que el anterior.

<details><summary>Pista</summary>

Una lista `historial: list[Message]`. En cada vuelta: añade el mensaje del usuario, llama a `chat(historial)`, añade la respuesta como `assistant`. Imprime `tokens_in` en cada turno y mira cómo crece.
</details>

**Listo cuando:** el modelo recuerda tu nombre en el turno 3 y ves crecer los tokens de entrada turno a turno.

---

## Ejercicio 1.3 — Tres personalidades (15 min)

**Qué hacer:** `dia1_chat.py` ya acepta `--system <archivo>`. Escribe en `system_prompts/` (`mentor.txt`, `tutor.txt`, `json.txt`) 3 system prompts para la **misma** pregunta (“¿Debería aprender Rust?”):
1. Un mentor técnico que responde en máximo 3 frases.
2. Un tutor que **nunca** da la respuesta, solo hace preguntas.
3. Un asistente que responde siempre en JSON con `{"respuesta": ..., "confianza": 0-1}`.

**Noción:** el system prompt fija el rol, el tono, las reglas y el formato **para toda la conversación**; el mensaje del usuario es la tarea concreta. Lo que deba cumplirse siempre va en el system prompt.

<details><summary>Pista</summary>

En Ollama el system prompt es un mensaje más con `role: "system"` al inicio de la lista. En Gemini va aparte, en `system_instruction` dentro de la configuración. Tu `LLMClient` ya debería traducir eso (lo hiciste el día 5).
</details>

**Listo cuando:** las tres respuestas son claramente distintas y la tercera se puede parsear con `json.loads`… casi siempre (lo comprobarás en 1.5).

---

## Ejercicio 1.4 — Streaming (20 min)

**Qué hacer:** completa `chat_stream` en `llm/ollama.py` y `llm/gemini.py` (un **generador asíncrono** de fragmentos de texto) y `turno_stream()` en `dia1_chat.py`. Pruébalo con `uv run dia1_chat.py --stream`. Mide dos tiempos:
- **TTFT** (*time to first token*): desde que envías hasta que llega el primer fragmento.
- **Tiempo total.**

**Noción:** el streaming no hace al modelo más rápido: el tiempo total es casi el mismo. Lo que cambia es la **latencia percibida**: el usuario ve texto en 300 ms en vez de esperar 5 s. En producción, TTFT es la métrica de experiencia de usuario y tiempo total la de capacidad.

<details><summary>Pista</summary>

- Gemini: `client.aio.models.generate_content_stream(...)` y un `async for` sobre el resultado; cada chunk trae `.text`.
- Ollama: `"stream": true` en `/api/chat`. Llega una línea JSON por fragmento; con `httpx` usa `client.stream("POST", ...)` y `aiter_lines()`. La última línea trae `"done": true` y las métricas.
- `print(fragmento, end="", flush=True)`.
- En Python, una función `async def` que hace `yield` es un generador asíncrono.
</details>

**Listo cuando:** ves el texto aparecer poco a poco y el script imprime TTFT y total para los dos proveedores.

---

## Ejercicio 1.5 — JSON “a mano” (25 min)

**Qué hacer:** escribe el `PROMPT` de `dia1_json_a_mano.py` (la carga de casos, la clasificación de fallos y el conteo ya están). El script toma los textos de `../datos/facturas.jsonl` (solo el campo `texto`) y pídele al modelo, **solo con el prompt**, que devuelva un JSON con `emisor`, `fecha` y `total`. Ejecútalo con los 10 textos en los dos proveedores y cuenta:
- cuántas respuestas se parsean con `json.loads` a la primera,
- cuántas traen texto extra (“Aquí tienes el JSON:”), bloques de markdown (` ```json `) o claves con otro nombre.

**Noción:** pedir un formato en el prompt es una **petición**, no una garantía. Los fallos de formato son el error más común al integrar un LLM en un sistema. Mañana verás la solución (salida estructurada nativa); hoy necesitas el **número de antes** para poder comparar.

<details><summary>Pista</summary>

Lee el archivo línea a línea con `json.loads` como el día 3 de la semana pasada. Envuelve el parseo de la respuesta en `try/except json.JSONDecodeError` y cuenta. Guarda las respuestas que fallan: te servirán para el diario.
</details>

**Listo cuando:** tienes una línea por proveedor del estilo `gemini: 8/10 parseables, 2 con markdown`.

---

## Ejercicio 1.6 *(extra)* — ¿Cuánto cuesta la memoria?

Haz 10 turnos con `dia1_chat.py` y grafica (o solo imprime) `tokens_in` por turno. ¿Crece lineal? ¿Qué harías si la conversación tuviera 200 turnos? Busca qué es *context window* y piensa dos estrategias.

---

## Para el diario
- ¿Por qué decimos que la API “no tiene estado”? ¿Qué implica para el costo?
- ¿Qué TTFT y qué tiempo total obtuviste con cada proveedor?
- Resultado de 1.5: ¿cuántas respuestas no se pudieron parsear y por qué?
