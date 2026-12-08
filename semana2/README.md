# Semana 2 — Construir con la API de un modelo

**Objetivo:** al final de la semana sabes hablar con un modelo como lo hace un AI engineer: conversaciones con estado, system prompts, streaming, salida estructurada, tool use y, sobre todo, **medir** si un prompt es mejor que otro. Lo demuestras con `extractor-estructurado`: texto libre de una factura → objeto Pydantic validado, con reintentos y un % de aciertos.

**Credencial:** certificado *Building with the Claude API* (Claude Academy).

## Antes de empezar: el curso es largo

*Building with the Claude API* dura **unas 9 horas** de video, con quizzes por módulo y una evaluación final. No cabe en los 45 minutos diarios de la sesión estándar, así que esta semana el reparto cambia:

| | Curso | Construir | Diario + commit |
|---|---|---|---|
| Días 1–4 | ~60 min | ~50 min | 10 min |
| Fin de semana | ~3 h: módulos restantes + evaluación final | — | — |

- **No necesitas pagar la API de Claude.** Mira los videos y aprueba los quizzes; los ejercicios de código los haces contra **Gemini** (capa gratuita) y **Ollama**, como dice el plan. Traducir cada idea de una API a otra es justo el ejercicio.
- **Velocidad 1.25–1.5x** en las partes que ya domines (autenticación, peticiones HTTP).
- Los módulos de **RAG, MCP y agentes** se repiten en las semanas 3–4 y en el mes 2: aquí basta con verlos para el quiz.
- Los nombres exactos de los módulos pueden variar; guíate por el tema.

## Cómo usar estas guías

Igual que la semana 1: **Qué hacer**, **Noción** (la idea, no la solución), **Pista** plegada (ábrela tras 15 minutos atascado) y **Listo cuando**. Lo marcado *(extra)* es opcional.

## Dónde va el código

```
semana2/
├── README.md                     ← esta página
├── dia1-mensajes-y-streaming.md
├── dia2-salida-estructurada-y-evals.md
├── dia3-tool-use.md
├── dia4-prompt-engineering.md
├── dia5-entregable-extractor.md
├── datos/
│   └── facturas.jsonl            ← 10 casos con resultado esperado (días 2, 4 y 5)
├── playground/                   ← código de partida de los días 1–4
└── extractor-estructurado/       ← código de partida del día 5
```

**El código de partida ya trae hecho todo lo que no es el tema del día:** configuración, clientes base de Ollama y Gemini, carga de datos, argumentos de línea de comandos, tablas, guardado de resultados, el endpoint de FastAPI y los dobles de prueba. Lo que te toca está marcado con `TODO <número de ejercicio>` y lanza `NotImplementedError` hasta que lo escribas. El mapa completo está en [playground/README.md](playground/README.md).

```bash
grep -rn "TODO" playground extractor-estructurado    # lo que te falta
```

El entregable del día 5 (`extractor-estructurado`) va en **su propio repositorio**, creado desde tu plantilla `fastapi-llm-template` con el botón *Use this template* de GitHub. La carpeta de aquí trae los archivos que le añades: [instrucciones](extractor-estructurado/README.md).

## El dato de práctica: `facturas.jsonl`

Cada línea es `{"id", "texto", "esperado"}`. `texto` es lo que le das al modelo; `esperado` es lo que debería devolver. Hay facturas de Ecuador, España, México y EE. UU., con trampas a propósito: coma decimal, fecha escrita en palabras, fecha de vencimiento junto a la de emisión, un descuento, un correo informal, una proforma que **no** es factura y un correo que no tiene nada que ver.

**No mires `esperado` mientras escribes el prompt.** Léelo solo para entender el formato. Si ajustas el prompt mirando las respuestas, tu % de aciertos deja de significar algo (es el mismo problema que entrenar con el set de test).

## Plan de la semana

| Día | Tema | Ejercicios | Módulos del curso |
|---|---|---|---|
| 1 | [Mensajes y streaming](dia1-mensajes-y-streaming.md) | Chat con historial, system prompts, streaming, JSON "a mano" | Introducción y acceso a la API |
| 2 | [Salida estructurada y evals](dia2-salida-estructurada-y-evals.md) | Esquemas en Gemini y Ollama, `chat_structured`, primer evaluador | Evaluación de prompts |
| 3 | [Tool use](dia3-tool-use.md) | Bucle de function calling a mano, herramientas que fallan | Tool use |
| 4 | [Prompt engineering](dia4-prompt-engineering.md) | Seis versiones de un prompt, medidas con tu evaluador | Prompt engineering + tutorial interactivo |
| 5 | [Entregable](dia5-entregable-extractor.md) | `extractor-estructurado` con reintentos, 15 casos y reporte | — |
| Fin de semana | — | — | Módulos restantes + **evaluación final** |

## Checklist

- [ ] Día 1 — `dia1_chat.py` con historial y streaming + experimento de JSON a mano en el diario
- [ ] Día 2 — `chat_structured` funcionando en los dos proveedores + `evaluar.py` imprime un %
- [ ] Día 3 — `dia3_herramientas.py` resuelve una pregunta que necesita 2 llamadas a herramientas
- [ ] Día 4 — tabla de 6 versiones del prompt con % y tokens en el diario
- [ ] Día 5 — `extractor-estructurado` en GitHub: tests en verde, 15 casos, reporte de aciertos
- [ ] Fin de semana — evaluación final aprobada → **certificado** en `../certificados/`
- [ ] Marca la credencial 3 en la tabla del [README principal](../README.md)

## Al cerrar cada día

1. Commit con lo que hiciste (aunque esté a medias).
2. 3–5 líneas en `../diario.md`, respondiendo las preguntas de cada guía con tus palabras.
