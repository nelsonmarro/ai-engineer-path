# Código de partida — `extractor-estructurado`

Estos archivos **se añaden** al repositorio que crees desde `fastapi-llm-template` (botón *Use this template*). No es un proyecto completo por sí solo: la app, la configuración, los clientes y el Dockerfile vienen de tu plantilla.

## Qué hay aquí

| Archivo | Ya hecho | Tu parte |
|---|---|---|
| `app/rutas_extraer.py` | Endpoint `POST /extraer` con los códigos 422 y 502 | — |
| `app/extractor.py` | `ResultadoExtraccion`, `ExtraccionFallida`, carga del prompt | `formatear_errores`, `extraer` |
| `app/factura.py` | Versión sin terminar, solo para que importe | Reemplázalo por tu `playground/schemas.py` terminado |
| `app/prompts/extraer.txt` | — | Pega tu mejor prompt del día 4 |
| `evals/casos.jsonl` | Los 10 casos de la semana | Añade 5 casos tuyos (paso 4) |
| `evals/comparar.py` | `CAMPOS`, `normalizar` | Pega tu `comparar` del día 2 |
| `evals/correr.py` | Todo el reporte | — |
| `tests/test_extractor.py` | `FakeLLMClient`, datos de ejemplo, helper async | El cuerpo de los 4 tests |

## Cómo montarlo (15 min)

1. **Plantilla al día (paso 1 de la guía).** En `fastapi-llm-template`, `app/llm/base.py` tiene que exportar lo mismo que `semana2/playground/llm/base.py`: `Message`, `StructuredResult`, `RespuestaInvalida`, `ErrorProveedor`, `validar_respuesta` y `LLMClient` con `chat_structured`. Copia esas piezas y tus implementaciones de `chat_structured` de Gemini y Ollama. La plantilla debe exponer la dependencia `get_llm_client` en `app/llm/factory.py`.
2. Crea `extractor-estructurado` desde la plantilla y clónalo.
3. Copia dentro las carpetas `app/`, `evals/` y `tests/` de aquí (se suman a las de la plantilla; no pisan nada salvo que ya tengas archivos con el mismo nombre).
4. En `app/main.py` de la plantilla añade:
   ```python
   from app.rutas_extraer import router as router_extraer
   app.include_router(router_extraer)
   ```
5. Comprueba que todo importa: `uv run pytest` debe dar **4 skipped** y ningún error.

> Si en tu plantilla usaste otros nombres (p. ej. `get_client` en vez de `get_llm_client`), ajusta los imports de `rutas_extraer.py`, `extractor.py`, `evals/correr.py` y `tests/test_extractor.py`. Son cuatro líneas.

## Comandos

```bash
uv run pytest                                              # tests sin red
LLM_PROVIDER=gemini uv run python -m evals.correr --intentos 1 --pausa 4
LLM_PROVIDER=gemini uv run python -m evals.correr --intentos 3 --pausa 4
LLM_PROVIDER=ollama uv run python -m evals.correr --intentos 3
uv run uvicorn app.main:app --reload                       # y prueba POST /extraer en /docs
```
