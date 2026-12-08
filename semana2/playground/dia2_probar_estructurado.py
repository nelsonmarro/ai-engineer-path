"""Día 2 — Prueba rápida de `chat_structured` con un caso (ejercicios 2.2, 2.3 y 2.4).

Uso:
    uv run dia2_probar_estructurado.py --proveedor gemini --caso 1
    uv run dia2_probar_estructurado.py --proveedor ollama --caso 3

Hecho todo: cuando termines los TODO de llm/gemini.py y llm/ollama.py, este script debería
imprimir la Factura. Si la validación falla, verás el JSON crudo y el error.
"""

import argparse
import asyncio

from datos import cargar_casos
from llm import ErrorProveedor, Message, RespuestaInvalida, crear_cliente
from schemas import Factura

PROMPT = "Extrae los datos de esta factura:\n\n{texto}"


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--proveedor", choices=["ollama", "gemini"], default="gemini")
    parser.add_argument("--caso", type=int, default=1)
    args = parser.parse_args()

    caso = cargar_casos(ids=[args.caso])[0]
    cliente = crear_cliente(args.proveedor)
    print(f"Caso {caso['id']} con {cliente.modelo}\n{caso['texto']}\n")

    try:
        r = await cliente.chat_structured([Message(role="user", content=PROMPT.format(texto=caso["texto"]))], Factura)
    except RespuestaInvalida as e:
        print(f"JSON crudo:\n{e.crudo}\n\nNo valida:\n{e.error}")
        return
    except ErrorProveedor as e:
        print(f"Error del proveedor: {e}")
        return

    print(r.objeto.model_dump_json(indent=2))
    print(f"\n[in {r.tokens_in} · out {r.tokens_out} · {r.latencia_ms:.0f} ms]")


if __name__ == "__main__":
    asyncio.run(main())
