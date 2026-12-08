"""Día 1 — Ejercicio 1.1: comprueba que los dos clientes responden. (Hecho.)

Uso:  uv run dia1_hola.py
"""

import asyncio

from llm import ErrorProveedor, Message, crear_cliente


async def main() -> None:
    for proveedor in ("ollama", "gemini"):
        cliente = crear_cliente(proveedor)
        try:
            r = await cliente.chat([Message(role="user", content="Responde solo: ok")])
            print(f"✓ {proveedor:<7} {r.modelo:<32} → {r.texto.strip()!r}  ({r.latencia_ms:.0f} ms)")
        except ErrorProveedor as e:
            print(f"✗ {proveedor:<7} {e}")


if __name__ == "__main__":
    asyncio.run(main())
