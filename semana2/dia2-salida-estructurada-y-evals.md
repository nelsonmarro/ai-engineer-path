# Día 2 — Salida estructurada y tu primer evaluador

**Meta del día:** que el modelo devuelva objetos Pydantic, no texto, en los dos proveedores, y tener un script que diga **con un número** qué tan bien extrae.

**Tiempo:** ~2 h · **Curso (~60 min):** módulo de **evaluación de prompts**: por qué evaluar, generar un dataset de prueba, correr la evaluación, calificar por código y con otro modelo.

**Referencias oficiales:**
- Gemini: [Structured output](https://ai.google.dev/gemini-api/docs/structured-output)
- Ollama: [Structured outputs](https://ollama.com/blog/structured-outputs) y el parámetro `format` en la [API](https://github.com/ollama/ollama/blob/main/docs/api.md)

---

## Ejercicio 2.1 — El modelo `Factura` (20 min)

**Qué hacer:** en `playground/schemas.py` ya están los campos y sus tipos. Te toca completar con Pydantic el objeto que quieres sacar de cada texto. Mira **un** caso de `facturas.jsonl` para ver los campos: `es_factura`, `emisor`, `identificacion_fiscal`, `numero`, `fecha`, `moneda`, `items` (cada uno con `descripcion`, `cantidad`, `precio_unitario`), `descuento`, `subtotal`, `impuesto`, `total`.

Añade **validaciones de negocio**:
- Si `es_factura` es `true`, `emisor`, `fecha` y `total` son obligatorios.
- `subtotal` ≈ suma de `cantidad × precio_unitario` − `descuento` (tolerancia de 0.01).
- `total` ≈ `subtotal` + `impuesto`.
- `moneda` es un código de 3 letras en mayúsculas.

**Noción:** el esquema tiene dos trabajos. Hacia el modelo, le **describe** qué quieres (las `description` de cada campo son parte del prompt). Hacia tu código, **garantiza** que lo que entra al sistema tiene sentido. La salida estructurada garantiza la *forma* del JSON, no que los números cuadren: eso lo validas tú.

<details><summary>Pista</summary>

- Dinero con `Decimal`, no `float` (`0.1 + 0.2` en float no da `0.3`).
- `fecha: date | None`: Pydantic convierte `"2026-11-03"` solo.
- Las reglas entre campos van en un `@model_validator(mode="after")`; lanza `ValueError` con un mensaje **que un humano (o un modelo) entienda**, p. ej. `"subtotal 61.50 no coincide con la suma de items 60.00"`. El día 5 le reenviarás ese mensaje al modelo.
- `Field(description="Fecha de emisión, no de vencimiento")` — las trampas del dataset se defienden aquí.
</details>

**Listo cuando:** `uv run dia2_validar_esperados.py` dice `Esperados válidos: 10/10` y `Mutaciones detectadas: 4/4`.

---

## Ejercicio 2.2 — Salida estructurada en Gemini (20 min)

**Qué hacer:** completa `chat_structured` en `llm/gemini.py`: pasa el **JSON Schema** del esquema en la configuración. La validación de la respuesta ya está hecha (`validar_respuesta`). Pruébalo con `uv run dia2_probar_estructurado.py --proveedor gemini --caso 1`.

**Noción:** con salida estructurada, el proveedor **restringe la generación** para que solo salgan tokens que respetan el esquema. Ya no “pides por favor” como en 1.5: el JSON sale siempre bien formado. Pero cada proveedor soporta **un subconjunto** de JSON Schema; lo que no soporta lo ignora o lo rechaza.

<details><summary>Pista</summary>

- `Factura.model_json_schema()` te da el esquema. Busca en la guía oficial de *Structured output* en qué campo de la configuración va el esquema y qué *mime type* hay que indicar (la API ha cambiado de nombres; fíate de la guía, no de tutoriales viejos).
- Si el esquema es rechazado, mira qué tiene: `$defs`/`$ref` por los modelos anidados, `anyOf` por los opcionales… Simplifica o prueba otra vez con la versión que documenta la guía.
</details>

**Listo cuando:** obtienes un objeto `Factura` válido del caso 1.

---

## Ejercicio 2.3 — Lo mismo en Ollama (15 min)

**Qué hacer:** completa `chat_structured` en `llm/ollama.py` usando el parámetro `format`. Pruébalo con `--proveedor ollama`.

**Noción:** misma idea, otra API. Fíjate en que un modelo local de 3–4B parámetros puede devolver JSON perfecto con **datos** equivocados: el formato está garantizado; la inteligencia, no.

<details><summary>Pista</summary>

En `/api/chat`, `"format"` acepta el JSON Schema completo (no solo la palabra `"json"`). Pon `temperature` a 0 en `options` para que sea más estable.
</details>

**Listo cuando:** el caso 1 sale como `Factura` válida desde Ollama.

---

## Ejercicio 2.4 — `chat_structured` en tu interfaz (5 min de lectura)

**Qué hacer:** la interfaz ya está declarada en `llm/base.py`. Léela y entiende el método genérico:

```python
async def chat_structured(self, messages: list[Message], schema: type[T]) -> StructuredResult[T]: ...
```

donde `StructuredResult` trae el objeto ya validado **más** los tokens y la latencia, como `ChatResult`. Tus implementaciones son las de 2.2 y 2.3. Fíjate en `RespuestaInvalida`: lleva dentro el JSON crudo y el error, porque el día 5 los necesitarás.

**Noción:** el resto de tu código pide “dame una `Factura`” sin saber cómo lo resuelve cada proveedor. Es la misma inversión de dependencias del día 5, ahora con genéricos.

<details><summary>Pista</summary>

`T = TypeVar("T", bound=BaseModel)`. `StructuredResult` puede ser un `BaseModel` genérico (`class StructuredResult(BaseModel, Generic[T])`). Si la validación falla, **no** lo escondas: deja que salga la `ValidationError` (o envuélvela en tu propia excepción con el JSON crudo dentro). El día 5 la vas a necesitar.
</details>

**Listo cuando:** `await cliente.chat_structured(msgs, Factura)` funciona con los dos clientes.

---

## Ejercicio 2.5 — `evaluar.py`: tu primer evaluador (30 min)

**Qué hacer:** completa la función `comparar` de `evaluar.py`. Lo demás ya está hecho: el script recorre los 10 casos, llama a `chat_structured`, compara campo a campo con `esperado` y al final imprime:

```
caso | válido | campos ok / campos totales | errores
...
TOTAL: 84 % de campos correctos · 8/10 válidos · tokens: 5 230 · 41 s
```

Decide **tú** cómo comparar cada campo:
- `numero`, `fecha`, `moneda`, `es_factura`: exactos.
- Importes: iguales con tolerancia de 0.01.
- `emisor`: normaliza (minúsculas, sin tildes ni puntuación) antes de comparar.
- `items`: misma cantidad de items y mismos `cantidad` y `precio_unitario`; la `descripcion` no se compara.

**Noción:** esto es una **eval con calificador por código**: barata, rápida y determinista. Funciona porque cada campo tiene una respuesta correcta. Cuando no la hay (¿el resumen es bueno?), se usa **otro modelo como juez**, como verás en el curso. Desde hoy, cualquier cambio de prompt o de modelo se decide con este script, no “a ojo”.

<details><summary>Pista</summary>

- Una función `comparar(obtenido: dict, esperado: dict) -> list[str]` que devuelva la lista de campos que fallan; `len()` te da el conteo.
- Para normalizar texto: `unicodedata.normalize("NFKD", s)` y quitar los caracteres combinados.
- Guarda cada corrida en `resultados/AAAA-MM-DD-HHMM-<modelo>.jsonl`. El día 4 vas a comparar corridas.
- Corre los casos en paralelo con `asyncio.gather` (lo practicaste en `paralelo.py`), pero con un `asyncio.Semaphore` para no pasarte del límite gratuito de Gemini.
</details>

**Listo cuando:** `uv run evaluar.py --proveedor gemini` y `--proveedor ollama` imprimen su %. Apunta los dos números: son tu **línea base**.

---

## Para el diario
- Compara con el ejercicio 1.5: ¿cuántos fallos de formato quedaron con salida estructurada?
- ¿Qué % sacó cada proveedor? ¿En qué casos fallaron? ¿Tienen algo en común?
- ¿Qué decisión de comparación te costó más (p. ej. el emisor)? ¿Por qué importa?
