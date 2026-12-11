"""Día 3 — Ejercicio 3.1: analizar un log JSONL sucio.

Uso:  uv run analizar.py
      uv run analizar.py --ruta otro_log.jsonl

Hecho: argumentos, la lista de modelos conocidos, la impresión del resumen y de las descartadas.
Tuyo:  leer_lineas, motivo_invalido y resumir_por_modelo. Solo librería estándar (sin pandas).
"""

import argparse
from pathlib import Path

from comun import imprimir_tabla, una_linea

RUTA_LOG = Path(__file__).parent.parent / "datos" / "respuestas.jsonl"
MODELOS_CONOCIDOS = {"qwen3:4b", "gemini-flash"}
CAMPOS_OBLIGATORIOS = ["id", "modelo", "tarea", "tokens_entrada", "tokens_salida", "latencia_ms", "exito", "fecha"]


def leer_lineas(ruta: Path) -> tuple[list[dict], list[tuple[int, str, str]]]:
    """Lee el JSONL LÍNEA A LÍNEA.

    Devuelve (registros, descartadas):
      - registros: los dicts que sí se pudieron parsear como JSON.
      - descartadas: una tupla (número_de_línea, motivo, texto_de_la_línea) por cada línea que NO es JSON.

    TODO 3.1:
      - Abre el archivo con encoding="utf-8" y recórrelo con `for n, linea in enumerate(archivo, 1)`.
      - Salta las líneas vacías.
      - `json.loads` dentro de un try/except: ¿qué excepción lanza cuando el texto no es JSON?
    """
    raise NotImplementedError("TODO 3.1: leer_lineas")


def motivo_invalido(registro: dict) -> str | None:
    """Devuelve None si el registro es usable, o un texto corto que diga por qué no lo es.

    Es JSON válido, pero los datos pueden venir mal. TODO 3.1 — decide y comprueba, por ejemplo:
      - ¿Están todos los CAMPOS_OBLIGATORIOS?
      - ¿Los tokens y la latencia son números (int) y no texto? ¿Pueden ser negativos?
      - ¿Una latencia de 0 ms tiene sentido?
      - ¿El modelo está en MODELOS_CONOCIDOS?
      - ¿La fecha se puede leer con datetime.fromisoformat?
    Ejemplo de motivo: "falta tokens_salida", "tokens_entrada negativo (-40)".

    Pregunta para el diario: ¿cuáles de estos problemas descartarías y cuáles corregirías
    (por ejemplo, "125" → 125)? Aquí basta con descartar.
    """
    raise NotImplementedError("TODO 3.1: motivo_invalido")


def resumir_por_modelo(registros: list[dict]) -> list[dict]:
    """Agrupa por modelo y devuelve una fila (dict) por modelo con estas claves:
        modelo, llamadas, latencia_media_ms, latencia_max_ms, tokens_salida_total, exito_pct

    TODO 3.1:
      - Agrupa con collections.defaultdict(list), con el modelo como clave.
      - Para cada grupo, calcula las métricas. `statistics.mean` te ayuda con la media.
      - Redondea: latencias sin decimales, % de éxito con 1 decimal.
    """
    raise NotImplementedError("TODO 3.1: resumir_por_modelo")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ruta", type=Path, default=RUTA_LOG)
    args = parser.parse_args()

    registros, no_json = leer_lineas(args.ruta)

    validos: list[dict] = []
    datos_raros: list[tuple[object, str]] = []
    for registro in registros:
        motivo = motivo_invalido(registro)
        if motivo is None:
            validos.append(registro)
        else:
            datos_raros.append((registro.get("id", "?"), motivo))

    total = len(registros) + len(no_json)
    print(f"Log: {args.ruta.name} · {total} líneas · {len(validos)} válidas · "
          f"{len(no_json)} no son JSON · {len(datos_raros)} con datos raros\n")

    imprimir_tabla(
        resumir_por_modelo(validos),
        ["modelo", "llamadas", "latencia_media_ms", "latencia_max_ms", "tokens_salida_total", "exito_pct"],
    )

    if no_json:
        print("\nLíneas que no son JSON:")
        for n, motivo, texto in no_json:
            print(f"  línea {n}: {motivo} → {una_linea(texto, 50)!r}")
    if datos_raros:
        print("\nRegistros descartados por datos raros:")
        for id_, motivo in datos_raros:
            print(f"  id {id_}: {motivo}")


if __name__ == "__main__":
    main()
