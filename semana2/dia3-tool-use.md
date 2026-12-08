# Día 3 — Tool use (function calling)

**Meta del día:** escribir **a mano** el bucle en el que el modelo pide ejecutar funciones tuyas, tú las ejecutas y le devuelves el resultado. Es la base de los agentes (semana 4) y de MCP (semana 3).

**Tiempo:** ~2 h · **Curso (~60 min):** módulo de **tool use**: definir herramientas con su esquema, el ciclo de petición → ejecución → resultado, varias herramientas, varias vueltas y herramientas integradas.

**Referencias oficiales:**
- Gemini: [Function calling](https://ai.google.dev/gemini-api/docs/function-calling)
- Ollama: parámetro `tools` en `/api/chat` ([API](https://github.com/ollama/ollama/blob/main/docs/api.md)). Necesitas un modelo con soporte de herramientas (`qwen3` lo tiene).

---

## Ejercicio 3.1 — Una herramienta, una vuelta (25 min)

**Qué hacer:** en `dia3_herramientas.py`, `fecha_actual` ya está escrita y declarada como ejemplo. Completa el bucle en `resolver()` y pregunta: “¿Qué día de la semana es hoy?”. Imprime cada paso:

```
→ usuario: ¿Qué día de la semana es hoy?
← modelo pide: fecha_actual({})
→ resultado: 2026-12-09T10:15:00
← modelo: Hoy es miércoles.
```

**Noción:** **el modelo no ejecuta nada.** Solo devuelve “quiero llamar a `fecha_actual` con estos argumentos”. Tu código decide si la ejecuta, la ejecuta y le manda el resultado en un mensaje nuevo. Luego el modelo responde con esa información. Son **dos** llamadas a la API para una sola pregunta.

<details><summary>Pista</summary>

- El SDK de Gemini puede ejecutar funciones de Python automáticamente. **Desactívalo** (o declara la herramienta con `FunctionDeclaration` en lugar de pasar la función): hoy quieres ver el bucle.
- En la respuesta, busca las partes que traen `function_call` (nombre y `args`). El resultado se devuelve como una parte `function_response` con el mismo nombre.
- Mantén el historial completo: pregunta del usuario, la petición de herramienta del modelo y tu respuesta, en orden.
</details>

**Listo cuando:** ves los cuatro pasos impresos y la respuesta final es correcta.

---

## Ejercicio 3.2 — El bucle (30 min)

**Qué hacer:** las funciones de Python de estas dos herramientas ya están escritas (incluida una `calcular` segura). Te toca **declararlas** en `DECLARACIONES`:
- `calcular(expresion: str) -> str`: evalúa operaciones aritméticas simples.
- `convertir_moneda(monto: float, de: str, a: str) -> str`: usa una **tabla fija** de tasas que inventes (USD, EUR, MXN).

Asegúrate de que `resolver()` es un **bucle**: mientras el modelo pida herramientas, ejecútalas y devuelve los resultados; cuando responda con texto, termina. Pon un **máximo de 5 vueltas**. Pregunta:

> “Si compro 3 libros de 45,90 € y pago en dólares, ¿cuánto pago y qué día es hoy?”

**Noción:** esto **es** un agente, en su forma mínima: un bucle de *pensar → actuar → observar* con un límite. El modelo puede pedir varias herramientas a la vez (en paralelo) o una tras otra según lo que obtenga. El límite de vueltas es tu freno de emergencia contra bucles infinitos y facturas inesperadas.

<details><summary>Pista</summary>

- Un diccionario `{"calcular": calcular, ...}` para despachar por nombre.
- Si una respuesta trae **varias** `function_call`, ejecútalas todas y devuelve **todas** las respuestas en el mismo turno.
- **No uses `eval()` sobre lo que diga el modelo** para `calcular`: es ejecutar código que no controlas. Usa el módulo `ast` para permitir solo números y `+ - * /`, o una librería pequeña de expresiones.
- Imprime los tokens de cada vuelta: verás que el costo se acumula.
</details>

**Listo cuando:** la pregunta se resuelve usando al menos 2 herramientas distintas, y el script nunca pasa de 5 vueltas.

---

## Ejercicio 3.3 — Herramientas que fallan (20 min)

**Qué hacer:** `convertir_moneda` ya lanza un error si la moneda no está en la tabla. Pregunta por yenes (JPY). Prueba dos versiones (completa `ejecutar()` y usa el flag `--capturar-errores`):
1. Dejas que la excepción tumbe el programa.
2. Capturas el error y se lo devuelves al modelo como resultado de la herramienta: `{"error": "Moneda JPY no soportada. Monedas disponibles: USD, EUR, MXN"}`.

**Noción:** un error devuelto al modelo es **información**: con un buen mensaje, el modelo se corrige, prueba otra cosa o le explica al usuario qué pasó. Es exactamente lo que harás el día 5 con los errores de validación de Pydantic.

**Listo cuando:** con la versión 2, el modelo le responde al usuario algo sensato sobre los yenes en vez de inventarse una tasa.

---

## Ejercicio 3.4 — Tool use como salida estructurada (15 min)

**Qué hacer:** `registrar_factura` ya está declarada en `extraer_con_herramienta()` con el esquema de `Factura`. Obliga al modelo a llamarla (modo de llamada forzada / *any*) con el texto del caso 3. Los argumentos que manda **son** tu factura.

**Noción:** es un truco que verás en el curso: cuando un proveedor no tiene salida estructurada (o no soporta tu esquema), forzar una herramienta te da el mismo resultado. Saber dos formas de llegar al mismo objeto te da margen al cambiar de proveedor.

<details><summary>Pista</summary>

En Gemini, la configuración de herramientas tiene un modo de llamada a funciones (`function_calling_config`) que puede obligar a llamar a una función concreta. Valida los `args` con `Factura.model_validate`.
</details>

**Listo cuando:** obtienes una `Factura` válida del caso 3 sin usar el parámetro de salida estructurada.

---

## Ejercicio 3.5 *(extra)* — El mismo bucle en Ollama

Repite 3.2 con Ollama. Anota las diferencias: cómo declaras las herramientas, cómo llegan las peticiones, cómo devuelves el resultado (rol `tool`). Esa lista es lo que tendrá que traducir tu `LLMClient` si algún día le añades `chat_with_tools`.

---

## Para el diario
- Explica con tus palabras quién ejecuta la herramienta y cuántas llamadas a la API hubo en 3.2.
- ¿Qué pasó en 3.3 con cada versión? ¿Qué hace que un mensaje de error sea útil para el modelo?
- ¿Por qué no se debe usar `eval()` con lo que devuelve un modelo?
