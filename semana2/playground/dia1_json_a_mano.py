"""Día 1 — Ejercicio 1.5: pedir JSON solo con el prompt y contar cuántas veces falla.

Uso:
    uv run dia1_json_a_mano.py --proveedor gemini
    uv run dia1_json_a_mano.py --proveedor ollama

Hecho: carga de casos, llamadas, clasificación de fallos, tabla y guardado.
Tuyo:  el PROMPT. Tienes que pedir un JSON con `emisor`, `fecha` y `total` SOLO con palabras.
"""

import argparse
import asyncio
import json

from config import settings
from datos import cargar_casos, guardar_corrida, imprimir_tabla, una_linea
from llm import ErrorProveedor, Message, crear_cliente

# TODO 1.5 — Escribe el prompt. Usa {texto} donde va la factura.
PROMPT = """TODO"""

CLAVES = {"emisor", "fecha", "total"}


def clasificar(respuesta: str) -> str:
    """Devuelve 'ok', 'markdown', 'texto_extra', 'claves_distintas' o 'no_json'."""
    limpio = respuesta.strip()
    if limpio.startswith("```"):
        return "markdown"
    try:
        datos = json.loads(limpio)
    except json.JSONDecodeError:
        return "texto_extra" if "{" in limpio else "no_json"
    if not isinstance(datos, dict) or set(datos) != CLAVES:
        return "claves_distintas"
    return "ok"


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--proveedor", choices=["ollama", "gemini"], default="gemini")
    args = parser.parse_args()

    if "TODO" in PROMPT:
        raise SystemExit("Primero escribe el PROMPT (TODO 1.5).")

    cliente = crear_cliente(args.proveedor)
    filas = []
    for caso in cargar_casos():
        try:
            r = await cliente.chat([Message(role="user", content=PROMPT.format(texto=caso["texto"]))])
            resultado, respuesta = clasificar(r.texto), r.texto
        except ErrorProveedor as e:
            resultado, respuesta = "error_proveedor", str(e)
        filas.append({"id": caso["id"], "resultado": resultado, "respuesta": una_linea(respuesta, 70)})
        print(f"caso {caso['id']:>2}: {resultado}")
        if args.proveedor == "gemini":
            await asyncio.sleep(settings.gemini_pausa_s)

    print()
    imprimir_tabla(filas, ["id", "resultado", "respuesta"])
    conteo: dict[str, int] = {}
    for f in filas:
        conteo[f["resultado"]] = conteo.get(f["resultado"], 0) + 1
    resumen = ", ".join(f"{n} {k}" for k, n in sorted(conteo.items()))
    print(f"\n{args.proveedor}: {conteo.get('ok', 0)}/{len(filas)} parseables · {resumen}")
    print(f"Guardado en {guardar_corrida(f'json-a-mano-{args.proveedor}', filas)}")


if __name__ == "__main__":
    asyncio.run(main())
