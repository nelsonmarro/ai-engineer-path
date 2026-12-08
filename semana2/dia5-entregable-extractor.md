# Día 5 — Entregable: `extractor-estructurado`

**Meta del día:** un servicio que recibe el texto de una factura y devuelve una `Factura` validada; si la validación falla, le reenvía el error al modelo y reintenta. Con 15 casos de prueba y un reporte del % de campos correctos.

**Tiempo:** ~2 h (el fin de semana es el colchón, compartido con la evaluación final del curso) · **Dónde:** repositorio nuevo `extractor-estructurado`, creado desde `fastapi-llm-template` con *Use this template*.

---

## Qué tiene que hacer

- `POST /extraer` → recibe `{"texto": "..."}` y devuelve la `Factura`, el número de intentos, los tokens totales y la latencia
- Si después de N intentos la factura sigue sin validar → **422** con los errores del último intento
- Si el texto no es una factura → `es_factura: false` (eso es un resultado válido, no un error)
- Proveedor elegible por variable de entorno, como en la plantilla
- `uv run python -m evals.correr` imprime el reporte con los 15 casos
- Tests sin red

## Código de partida

La carpeta [`semana2/extractor-estructurado/`](extractor-estructurado/README.md) trae hechos el endpoint, el reporte de evals y el cliente falso de los tests; tú escribes `extraer`, `formatear_errores`, `comparar` y el cuerpo de los tests. Su README explica cómo añadirla al repo creado desde la plantilla.

## Estructura final

```
extractor-estructurado/
├── app/
│   ├── main.py            ← añade /extraer
│   ├── schemas.py         ← Factura (de tu playground) + modelos de petición/respuesta
│   ├── extractor.py       ← la lógica de extracción con reintentos
│   ├── prompts/
│   │   └── extraer.txt    ← tu mejor versión del día 4
│   └── llm/               ← de la plantilla + chat_structured del día 2
├── evals/
│   ├── casos.jsonl        ← los 10 de facturas.jsonl + 5 tuyos
│   └── correr.py          ← tu evaluar.py, ordenado
└── tests/
```

---

## Paso 1 — Sube lo que aprendiste a la plantilla (15 min)

**Qué hacer:** antes de crear el repo nuevo, añade `chat_structured` y `StructuredResult` del día 2 a `fastapi-llm-template` (con un test). Luego crea `extractor-estructurado` desde la plantilla.

**Noción:** la plantilla crece con el plan. Cada semana, lo que sea reutilizable va a la plantilla; lo específico del proyecto, al proyecto.

---

## Paso 2 — Extracción con reintentos (35 min)

**Qué hacer:** en `app/extractor.py`, una función `extraer(texto, cliente, max_intentos=3)`:
1. Llama a `chat_structured` con tu prompt y el texto.
2. Si la `Factura` valida → la devuelves.
3. Si falla la validación (de forma **o** de negocio, p. ej. “el total no cuadra”), añades al historial la respuesta del modelo y un mensaje de usuario con **los errores exactos**, y vuelves a llamar.
4. Al agotar los intentos, lanzas una excepción con los errores del último intento.

**Noción:** es el patrón del día 3.3 (un error devuelto es información), aplicado a la validación: el modelo corrige mucho mejor cuando sabe **qué** está mal (“subtotal 61.50 no coincide con la suma de items 60.00”) que cuando solo vuelve a intentar. Cuenta tokens y latencia **de todos los intentos**: un reintento duplica el costo de esa petición.

<details><summary>Pista</summary>

- Para el reintento necesitas el JSON crudo que devolvió el modelo; por eso el día 2 no escondimos el error. Si tu excepción lo lleva dentro, lo añades al historial como mensaje `assistant`.
- `ValidationError.errors()` da una lista con `loc` y `msg` por error. Formatéala en líneas cortas: `- total: el total no coincide con subtotal + impuesto`.
- No reintentes errores de red o 429 con este mecanismo: eso es otra cosa (backoff), no un problema de la respuesta.
</details>

**Listo cuando:** forzando un fallo (p. ej. un caso donde el modelo suele equivocarse con el descuento) ves en el log el intento 1 fallido, el mensaje de error enviado y el intento 2 correcto.

---

## Paso 3 — El endpoint (15 min)

**Qué hacer:** `POST /extraer` usando `extraer()`. Errores del proveedor → 502 (como en la plantilla). Validación imposible tras N intentos → 422 con los errores.

**Noción:** distingue tres tipos de fallo, porque quien llame a tu API reacciona distinto a cada uno: entrada inválida (422 automático de FastAPI), el modelo no logró un resultado válido (422 con detalle) y el proveedor no respondió (502, se puede reintentar más tarde).

---

## Paso 4 — 15 casos (20 min)

**Qué hacer:** copia los 10 casos de `semana2/datos/facturas.jsonl` a `evals/casos.jsonl` y **escribe 5 más**, cada uno con una trampa nueva. Ideas:
- Factura con IVA a 0 % y a 15 % en líneas distintas
- Montos con separador de miles (`1.250,00` y `1,250.00`)
- Texto con errores de OCR (`T0TAL`, `l` en vez de `1`)
- Nota de crédito (¿es factura?)
- Factura en la que el total impreso está **mal calculado** — decide qué debería hacer tu sistema y escríbelo en el README

**Noción:** el dataset de evaluación es un activo del proyecto, igual que el código. Los casos fáciles dicen poco; los que importan son los que reflejan cómo falla el sistema en el mundo real.

**Listo cuando:** 15 casos, cada uno con su `esperado` validado por `Factura.model_validate` (excepto el que decidas que debe fallar, si lo tienes).

---

## Paso 5 — Reporte (15 min)

**Qué hacer:** `evals/correr.py` (tu `evaluar.py` ordenado) que llame a `extraer()` con reintentos e imprima por caso y en total:
- % de campos correctos
- casos válidos al primer intento / tras reintento / fallidos
- tokens y tiempo totales

**Noción:** con el reporte puedes responder la pregunta que de verdad importa: **¿los reintentos valen lo que cuestan?** Corre una vez con `max_intentos=1` y otra con `3` y compara.

**Listo cuando:** el reporte sale para los dos proveedores y tienes las dos corridas (1 y 3 intentos) pegadas en el README.

---

## Paso 6 — Tests sin red (20 min)

**Qué hacer:** como mínimo:
1. `extraer()` con un cliente falso que devuelve un JSON inválido la primera vez y uno válido la segunda → devuelve la factura con `intentos == 2`.
2. Cliente falso que siempre devuelve inválido → excepción tras `max_intentos`.
3. El mensaje de reintento que recibe el cliente falso **contiene** el texto del error de validación.
4. Los validadores de `Factura`: un caso que pasa y uno con el total mal que falla.

**Noción:** los tests prueban **tu lógica** (reintentos, mensajes, validaciones), no al modelo. La calidad del modelo la mide `evals/`. Son dos cosas distintas y las dos hacen falta.

<details><summary>Pista</summary>

El cliente falso puede recibir en el constructor una lista de respuestas para ir devolviendo en orden y guardar en una lista los `messages` que recibió en cada llamada. Así el test 3 solo revisa el último mensaje recibido.
</details>

---

## Criterio de terminado

- [ ] `uv run pytest` en verde, sin red
- [ ] `/extraer` funciona con los dos proveedores
- [ ] 15 casos en `evals/casos.jsonl`
- [ ] Reporte con 1 y 3 intentos, para los dos proveedores, en el README
- [ ] README con: qué hace, cómo correrlo, cómo correr las evals, la tabla de resultados y **qué falla todavía y por qué**
- [ ] `chat_structured` subido a `fastapi-llm-template`
- [ ] Repositorio público en GitHub

## Extras (si te sobra tiempo)
- Soporta un segundo tipo de documento (CV o contrato) con otro esquema, reutilizando `extraer()` sin cambiarlo
- `POST /extraer/lote` que procese varios textos en paralelo con un semáforo
- Un juez con modelo (*model-based grading*, del curso) que califique de 1 a 5 si las `descripcion` de los items son fieles al texto

## Para el diario
- ¿Cuántos casos rescataron los reintentos? ¿Cuánto costaron en tokens?
- ¿Qué % final sacaste con cada proveedor? ¿Cuál elegirías para producción y por qué?
- ¿Qué parte de la semana te costó más y qué repasarías?
