"""Día 3 — Tool use con Gemini, bucle escrito a mano (ejercicios 3.1 a 3.4).

Uso:
    uv run dia3_herramientas.py "¿Qué día de la semana es hoy?"                       # 3.1
    uv run dia3_herramientas.py "Si compro 3 libros de 45,90 € y pago en dólares, ¿cuánto pago y qué día es hoy?"   # 3.2
    uv run dia3_herramientas.py "¿Cuántos yenes son 100 dólares?"                      # 3.3 (falla)
    uv run dia3_herramientas.py "¿Cuántos yenes son 100 dólares?" --capturar-errores   # 3.3
    uv run dia3_herramientas.py --factura 3                                             # 3.4

Hecho: las tres funciones de Python (incluida una `calcular` segura), la declaración de
       `fecha_actual` como ejemplo, la configuración del cliente y la impresión de cada paso.
Tuyo:  declarar `calcular` y `convertir_moneda`, el bucle (`resolver`), el manejo de errores
       de 3.3 y forzar la herramienta en 3.4.
"""

import argparse
import ast
import json
import operator
from datetime import datetime

from google import genai
from google.genai import types

from config import settings
from datos import cargar_casos
from schemas import Factura

# ---------------------------------------------------------------------------
# Las herramientas: funciones normales de Python. (Hecho.)
# ---------------------------------------------------------------------------

TASAS_A_USD = {"USD": 1.0, "EUR": 1.08, "MXN": 0.055}  # inventadas, fijas a propósito


def fecha_actual() -> str:
    return datetime.now().isoformat(timespec="seconds")


_OPERADORES = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def calcular(expresion: str) -> str:
    """Evalúa + - * / con números. NUNCA uses eval() con texto que viene de un modelo:
    ejecutaría cualquier código. Aquí se recorre el árbol sintáctico y solo se permiten números y 4 operadores."""

    def evaluar(nodo: ast.AST) -> float:
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
            return nodo.value
        if isinstance(nodo, ast.BinOp) and type(nodo.op) in _OPERADORES:
            return _OPERADORES[type(nodo.op)](evaluar(nodo.left), evaluar(nodo.right))
        if isinstance(nodo, ast.UnaryOp) and isinstance(nodo.op, ast.USub):
            return -evaluar(nodo.operand)
        raise ValueError(f"Expresión no permitida: {expresion!r}")

    return str(round(evaluar(ast.parse(expresion.replace(",", "."), mode="eval").body), 6))


def convertir_moneda(monto: float, de: str, a: str) -> str:
    de, a = de.upper(), a.upper()
    for moneda in (de, a):
        if moneda not in TASAS_A_USD:
            raise ValueError(f"Moneda {moneda} no soportada. Monedas disponibles: {', '.join(TASAS_A_USD)}")
    return f"{monto * TASAS_A_USD[de] / TASAS_A_USD[a]:.2f} {a}"


HERRAMIENTAS = {"fecha_actual": fecha_actual, "calcular": calcular, "convertir_moneda": convertir_moneda}

# ---------------------------------------------------------------------------
# Declaraciones: lo que el MODELO ve de cada herramienta.
# ---------------------------------------------------------------------------

DECLARACIONES = [
    types.FunctionDeclaration(
        name="fecha_actual",
        description="Devuelve la fecha y hora actuales en formato ISO 8601. Úsala para cualquier pregunta sobre hoy.",
        parameters_json_schema={"type": "object", "properties": {}},
    ),
    # TODO 3.2 — Declara `calcular` y `convertir_moneda` siguiendo el ejemplo de arriba.
    #   El JSON Schema de `parameters_json_schema` describe los argumentos: tipos, descripciones y `required`.
    #   Las descripciones son prompt: di cuándo usar cada herramienta y en qué formato van los argumentos.
]

# ---------------------------------------------------------------------------
# Impresión de pasos. (Hecho.)
# ---------------------------------------------------------------------------


def paso_usuario(texto: str) -> None:
    print(f"→ usuario: {texto}")


def paso_pide(nombre: str, args: dict) -> None:
    print(f"← modelo pide: {nombre}({json.dumps(args, ensure_ascii=False)})")


def paso_resultado(resultado: dict) -> None:
    print(f"→ resultado: {json.dumps(resultado, ensure_ascii=False)}")


def paso_respuesta(texto: str, vueltas: int, tokens: int) -> None:
    print(f"← modelo: {texto}\n\n[{vueltas} llamadas a la API · {tokens} tokens]")


def crear_config(**extra) -> types.GenerateContentConfig:
    """Config con las herramientas y SIN ejecución automática: el bucle lo escribes tú."""
    return types.GenerateContentConfig(
        temperature=0,
        tools=[types.Tool(function_declarations=DECLARACIONES)],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        **extra,
    )


# ---------------------------------------------------------------------------
# Tu parte
# ---------------------------------------------------------------------------


def ejecutar(nombre: str, args: dict, capturar_errores: bool) -> dict:
    """Ejecuta una herramienta y devuelve el dict que se le manda al modelo.

    TODO 3.3 — Hoy solo funciona el camino feliz. Si `capturar_errores` es True, captura la
    excepción y devuelve {"error": "<mensaje útil>"} en lugar de dejar que el programa caiga.
    """
    funcion = HERRAMIENTAS[nombre]
    return {"resultado": funcion(**args)}


def resolver(client: genai.Client, pregunta: str, max_vueltas: int, capturar_errores: bool) -> None:
    """El bucle de tool use.

    TODO 3.1 / 3.2:
      historial = [Content(role="user", ...)] con la pregunta.
      Repite hasta max_vueltas:
        1. Llama a client.models.generate_content(model=settings.gemini_model, contents=historial, config=crear_config()).
        2. Suma los tokens (response.usage_metadata).
        3. Si la respuesta NO trae llamadas a funciones (response.function_calls) → imprime la respuesta y termina.
        4. Si las trae: añade al historial el contenido del modelo TAL CUAL (response.candidates[0].content),
           ejecuta CADA llamada con `ejecutar`, y añade UN Content con rol "user" que tenga una
           Part.from_function_response(name=..., response=...) por cada resultado.
      Si se agotan las vueltas, avísalo.
    Usa paso_usuario / paso_pide / paso_resultado / paso_respuesta para imprimir.
    """
    raise NotImplementedError("TODO 3.1 / 3.2")


def extraer_con_herramienta(client: genai.Client, id_caso: int) -> None:
    """Ejercicio 3.4: tool use como salida estructurada."""
    caso = cargar_casos(ids=[id_caso])[0]
    registrar = types.FunctionDeclaration(
        name="registrar_factura",
        description="Registra los datos extraídos de una factura.",
        parameters_json_schema=Factura.model_json_schema(),
    )
    # TODO 3.4 — Construye una config con SOLO la herramienta `registrar_factura` y un
    #   tool_config cuyo function_calling_config OBLIGUE a llamarla (modo y nombres permitidos).
    #   Luego llama al modelo con el texto del caso, toma los `args` de la llamada y valídalos
    #   con Factura.model_validate(...). Imprime el resultado con model_dump_json(indent=2).
    raise NotImplementedError("TODO 3.4")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pregunta", nargs="?")
    parser.add_argument("--max-vueltas", type=int, default=5)
    parser.add_argument("--capturar-errores", action="store_true", help="ejercicio 3.3, versión 2")
    parser.add_argument("--factura", type=int, metavar="ID_CASO", help="ejercicio 3.4")
    args = parser.parse_args()

    client = genai.Client(api_key=settings.gemini_api_key or None)
    if args.factura:
        extraer_con_herramienta(client, args.factura)
    elif args.pregunta:
        paso_usuario(args.pregunta)
        resolver(client, args.pregunta, args.max_vueltas, args.capturar_errores)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
