# Diario de aprendizaje

3–5 líneas al final de cada sesión. Formato sugerido:

```
## AAAA-MM-DD — Semana N
- Qué estudié:
- Qué construí:
- Qué aprendí (con mis palabras):
- Bloqueos / dudas:
```

---

## 2026-11-21 - Semana 1

- Que estudié: llamar a varios llm desde codigo (Ollama y Gemini Api). Comparar metricas entre los 2 usando las mismas pregutas
- Que construi: Varios ejecutables en py para interactuar con los modelos
- Que aprendi:
  Que se puede medir las metricas de los modelos para estudiar su eficacia y performance.
  A comparar entre 2 modelos para escoger el mejor. En mis pruegas entre Ollama usando qwen3.5:4b y gemini-3.5-flash-lite, pude ver que gemini
  tuvo menos latencia siempre, pero uso mas tokens de salida en 2 de 3 preguntas. Ollama en cambio simpre uso mas tokens de entrada que gemini.
  Al parecer cada modelo tiene su forma especifica de como cuenta los tokens de entrada y salida.

- Bloqueos / dudas:
  Me costo encontrar los campos correctos del json de la respuesta para extraer los valores de las metricas, ver la API reference
  siempre ayuda mucho con esto.
