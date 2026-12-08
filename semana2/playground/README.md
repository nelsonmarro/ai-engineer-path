# Playground — Semana 2

Código de partida de la semana. Todo lo que **no** es el tema del ejercicio ya está escrito (configuración, clientes base, carga de datos, argumentos, tablas, guardado de resultados). Lo que te toca está marcado con `TODO <número de ejercicio>` y, si lo ejecutas antes de hacerlo, lanza `NotImplementedError("TODO ...")`.

## Arranque

```bash
cd semana2/playground
cp .env.example .env      # y pon tu GEMINI_API_KEY
uv sync
uv run dia1_hola.py       # ejercicio 1.1: los dos modelos deberían responder "ok"
```

Para ver qué te falta en cualquier momento:

```bash
grep -rn "TODO" --include="*.py" --include="*.txt" .
```

## Mapa de archivos

| Archivo | Ya hecho | Tu parte |
|---|---|---|
| `config.py` | Lee `.env` | — |
| `datos.py` | Casos, normalizar texto, tablas, guardar corridas, cronómetro | — |
| `llm/base.py` | `Message`, `ChatResult`, `StructuredResult`, `LLMClient`, errores, `validar_respuesta` | Léelo antes del día 2 |
| `llm/ollama.py` | `chat` | `chat_stream` (1.4), `chat_structured` (2.3) |
| `llm/gemini.py` | `chat`, traducción de roles y system prompt | `chat_stream` (1.4), `chat_structured` (2.2) |
| `dia1_hola.py` | Todo | — (es el 1.1) |
| `dia1_chat.py` | Bucle, argumentos, métricas | `turno` (1.2), `turno_stream` (1.4) |
| `system_prompts/*.txt` | — | Los tres system prompts (1.3) |
| `dia1_json_a_mano.py` | Llamadas, clasificación de fallos, conteo | `PROMPT` (1.5) |
| `schemas.py` | Campos y tipos | Descripciones, `moneda`, `validar_negocio` (2.1), `FacturaConRazonamiento` (4.5) |
| `dia2_validar_esperados.py` | Todo | — (comprueba tu 2.1) |
| `dia2_probar_estructurado.py` | Todo | — (prueba tu 2.2–2.4 con un caso) |
| `evaluar.py` | Concurrencia, pausas, errores, tabla, guardado | `comparar` (2.5) |
| `dia3_herramientas.py` | Funciones de las herramientas, una declaración de ejemplo, impresión | Declaraciones (3.2), `resolver` (3.1–3.2), `ejecutar` (3.3), `extraer_con_herramienta` (3.4) |
| `prompts/v0.txt` | El prompt ingenuo | `v1`–`v5` (día 4) |
| `dia4_comparar_corridas.py` | Todo | — (te da la columna "mejoraron / empeoraron") |

## Orden de trabajo

1. **Día 1:** `dia1_hola.py` → `dia1_chat.py` (1.2, 1.3, 1.4) → `dia1_json_a_mano.py`.
2. **Día 2:** `schemas.py` + `dia2_validar_esperados.py` → `llm/gemini.py` y `llm/ollama.py` (`chat_structured`) + `dia2_probar_estructurado.py` → `evaluar.py`.
3. **Día 3:** `dia3_herramientas.py`.
4. **Día 4:** `prompts/v1..v5.txt` + `evaluar.py --prompt` + `dia4_comparar_corridas.py --ultimas 2`.
5. **Día 5:** carpeta [`../extractor-estructurado/`](../extractor-estructurado/README.md).

> `chat_structured` ya está declarado en la interfaz y la clase `StructuredResult` ya existe: el ejercicio 2.4 se reduce a terminar las dos implementaciones (2.2 y 2.3) y entender por qué el genérico `StructuredResult[T]` te devuelve un objeto tipado.
