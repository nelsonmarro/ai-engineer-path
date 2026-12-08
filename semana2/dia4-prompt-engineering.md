# Día 4 — Prompt engineering medido

**Meta del día:** aplicar las técnicas de prompt engineering una por una al prompt del extractor y **medir** con `evaluar.py` cuál sube el % de aciertos, cuál no cambia nada y cuál solo cuesta más tokens.

**Tiempo:** ~2 h · **Curso (~30 min):** módulo de **prompt engineering** (ser claro y directo, especificidad, etiquetas XML, ejemplos). **Tutorial (~30 min):** [Tutorial interactivo de prompt engineering de Anthropic](https://github.com/anthropics/prompt-eng-interactive-tutorial), capítulos 1–6 (léelos rápido; las ideas ya las vas a practicar aquí).

> Los notebooks del tutorial llaman a la API de Claude, que es de pago. No hace falta ejecutarlos: **lee** cada capítulo y aplica la técnica en los ejercicios de abajo contra Gemini y Ollama.

---

## Cómo funciona el día

Vas a escribir **seis versiones** del prompt del extractor, en archivos separados (`prompts/v0.txt` … `prompts/v5.txt`). Después de cada versión corres `evaluar.py` con **el mismo modelo y temperatura 0** y apuntas una fila:

| versión | técnica | % campos ok | válidos | tokens totales | casos que mejoraron / empeoraron |
|---|---|---|---|---|---|
| v0 | ingenuo | | | | |
| … | | | | | |

**Regla:** cambia **una sola cosa** por versión. Si cambias tres, no sabrás cuál funcionó.

<details><summary>Pista para preparar el terreno (10 min)</summary>

Haz que `evaluar.py` acepte `--prompt prompts/v3.txt` y que el texto de la factura se inserte en el prompt con un marcador (p. ej. `{texto}`). Así cada versión es solo un archivo de texto, y las corridas guardadas en `resultados/` llevan el nombre de la versión.
</details>

---

## Ejercicio 4.1 — v0: el prompt ingenuo (10 min)

**Qué hacer:** `Extrae los datos de esta factura: {texto}`. Con salida estructurada activada. Corre y apunta.

**Noción:** es tu control. Con un esquema bien descrito ya puede salir bastante bien; lo interesante es ver **dónde** falla (¿la proforma? ¿la fecha de vencimiento? ¿la coma decimal?).

---

## Ejercicio 4.2 — v1: claro y directo + rol (capítulos 2 y 3) (15 min)

**Qué hacer:** añade contexto: quién eres (“asistente de contabilidad que procesa facturas de Latinoamérica, España y EE. UU.”), para qué se usan los datos y reglas explícitas para los casos difíciles que viste en v0. Puedes ponerlo en el system prompt.

**Noción:** la prueba del capítulo 2: si le dieras este prompt a un compañero nuevo sin contexto, ¿sabría qué hacer con una proforma? Si la respuesta es “depende”, el modelo tampoco lo sabe.

---

## Ejercicio 4.3 — v2: separar datos de instrucciones (capítulo 4) (10 min)

**Qué hacer:** mete el texto de la factura entre etiquetas `<factura>…</factura>` y refiérete a ellas en las instrucciones.

**Noción:** el texto de entrada puede contener frases que parecen instrucciones (“Este documento no es una factura”, “Pague antes de…”). Delimitarlo le deja claro al modelo qué es **dato** y qué es **orden**. Es también tu primera defensa contra la inyección de prompts (mes 4).

---

## Ejercicio 4.4 — v3: formato de salida (capítulo 5) (10 min)

**Qué hacer:** como ya usas salida estructurada, la forma del JSON está garantizada. Aquí trabaja el **formato de los valores**: fechas en ISO 8601, moneda en código ISO 4217, importes con punto decimal, `null` cuando un dato no aparece (en vez de inventarlo). Mejora las `description` del esquema **o** el prompt, pero no ambas en la misma versión.

**Noción:** las `description` del esquema también son prompt. A veces es mejor poner la regla junto al campo que en un párrafo general.

---

## Ejercicio 4.5 — v4: pensar paso a paso (capítulo 6) (20 min)

**Qué hacer:** pide al modelo que **primero** razone (¿es una factura?, ¿qué fecha es la de emisión?, ¿cuadran los números?) y **después** dé el resultado. Para eso añade al esquema un campo `razonamiento: str` **como primer campo**.

**Noción:** el modelo genera de izquierda a derecha: si el razonamiento va antes que los datos, los datos se generan “después de pensar”. Si va al final, es una justificación a posteriori que no ayuda. Pensar cuesta tokens de salida (los más caros y los más lentos): mide si el % sube lo suficiente para pagarlo.

<details><summary>Pista</summary>

El campo `razonamiento` no lo comparas en `evaluar.py`. Mira algunos razonamientos de los casos fallidos: a veces muestran **exactamente** qué regla del prompt no se entendió.
</details>

---

## Ejercicio 4.6 — v5: ejemplos (capítulo 7 del tutorial) (15 min)

**Qué hacer:** añade **dos** ejemplos completos (texto → JSON esperado) dentro de `<ejemplos>`. **Inventa** facturas nuevas para los ejemplos; no uses ninguna de `facturas.jsonl`.

**Noción:** los ejemplos (*few-shot*) suelen ser la técnica más potente, pero tienen dos trampas: si copias un caso del set de prueba, el % sube de mentira; y el modelo tiende a **imitar** los ejemplos (si los dos son de Ecuador en USD, puede empezar a poner USD a todo). Elige ejemplos variados.

---

## Ejercicio 4.7 — El otro modelo (10 min)

**Qué hacer:** corre tu **mejor** versión con el otro proveedor.

**Noción:** un prompt optimizado para un modelo no siempre es el mejor para otro. Si cambias de modelo, vuelves a medir. Por eso el evaluador es más valioso que cualquier prompt concreto.

**Listo cuando:** la tabla tiene 6 filas con un modelo más una fila con el otro, y está copiada en el diario.

---

## Para el diario
- Pega la tabla. ¿Qué técnica subió más el %? ¿Alguna lo bajó?
- ¿Valió la pena el paso a paso en tokens frente a lo que mejoró?
- ¿Qué caso no logró resolver ninguna versión? ¿Por qué crees que es difícil?
