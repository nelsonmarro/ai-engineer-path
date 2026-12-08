"""Día 1 — Chat de terminal (ejercicios 1.2, 1.3, 1.4 y 1.6).

Uso:
    uv run dia1_chat.py --proveedor gemini
    uv run dia1_chat.py --proveedor ollama --system system_prompts/mentor.txt
    uv run dia1_chat.py --proveedor gemini --stream

Hecho: argumentos, bucle de entrada, carga del system prompt e impresión de métricas.
Tuyo:  `turno` (1.2) y `turno_stream` (1.4). Los system prompts de 1.3 van en system_prompts/.
"""

import argparse
import asyncio
from pathlib import Path

from llm import ChatResult, ErrorProveedor, LLMClient, Message, crear_cliente


async def turno(cliente: LLMClient, historial: list[Message], texto_usuario: str) -> ChatResult:
    """Un turno de conversación. Debe dejar `historial` actualizado.

    TODO 1.2:
      1. Añade el mensaje del usuario al historial.
      2. Llama al modelo con el historial COMPLETO.
      3. Añade la respuesta al historial con el rol correcto.
      4. Devuelve el ChatResult.
    """
    raise NotImplementedError("TODO 1.2")


async def turno_stream(
    cliente: LLMClient, historial: list[Message], texto_usuario: str
) -> tuple[str, float, float]:
    """Como `turno`, pero imprime la respuesta según llega.

    Devuelve (texto_completo, ttft_ms, total_ms).

    TODO 1.4:
      - Usa `cliente.chat_stream(...)` con `async for`.
      - Imprime cada fragmento con print(fragmento, end="", flush=True).
      - Mide el tiempo hasta el PRIMER fragmento (TTFT) y el total, con time.perf_counter().
      - No olvides actualizar el historial igual que en `turno`.
    """
    raise NotImplementedError("TODO 1.4")


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--proveedor", choices=["ollama", "gemini"], default="gemini")
    parser.add_argument("--modelo", help="por defecto, el del .env")
    parser.add_argument("--system", type=Path, help="archivo de texto con el system prompt (1.3)")
    parser.add_argument("--stream", action="store_true", help="imprime la respuesta según llega (1.4)")
    args = parser.parse_args()

    cliente = crear_cliente(args.proveedor, args.modelo)
    historial: list[Message] = []
    if args.system:
        historial.append(Message(role="system", content=args.system.read_text(encoding="utf-8")))

    print(f"Chat con {cliente.modelo}. Escribe 'salir' para terminar.\n")
    n = 0
    while True:
        try:
            texto = input("tú > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not texto:
            continue
        if texto.lower() == "salir":
            break
        n += 1

        try:
            if args.stream:
                print("modelo > ", end="", flush=True)
                _, ttft_ms, total_ms = await turno_stream(cliente, historial, texto)
                print(f"\n   [turno {n} · TTFT {ttft_ms:.0f} ms · total {total_ms:.0f} ms]\n")
            else:
                r = await turno(cliente, historial, texto)
                print(f"modelo > {r.texto}")
                # 1.6: fíjate cómo crece tokens_in turno a turno.
                print(f"   [turno {n} · in {r.tokens_in} · out {r.tokens_out} · {r.latencia_ms:.0f} ms]\n")
        except ErrorProveedor as e:
            print(f"\n[error del proveedor] {e}\n")

    print(f"\nFin. Mensajes en el historial: {len(historial)}")


if __name__ == "__main__":
    asyncio.run(main())
