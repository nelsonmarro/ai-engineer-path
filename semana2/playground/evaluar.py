"""Día 2 (ejercicio 2.5) y día 4 — Evaluador del extractor.

Uso:
    uv run evaluar.py --proveedor gemini
    uv run evaluar.py --proveedor ollama --prompt prompts/v2.txt
    uv run evaluar.py --proveedor gemini --prompt prompts/v4.txt --schema FacturaConRazonamiento
    uv run evaluar.py --proveedor gemini --casos 3 8 9      # solo algunos casos

Hecho: argumentos, concurrencia con semáforo y pausas para el límite gratuito de Gemini,
       llamadas, manejo de errores, tabla, totales y guardado en resultados/.
Tuyo:  `comparar` — decidir cómo se compara cada campo (es la parte que enseña).
"""

import argparse
import asyncio
from decimal import Decimal
from pathlib import Path

import schemas
from config import settings
from datos import RAIZ, Cronometro, cargar_casos, guardar_corrida, imprimir_tabla, normalizar
from llm import ErrorProveedor, LLMClient, Message, RespuestaInvalida, crear_cliente

# Campos que se cuentan. `items` cuenta como UN campo (bien o mal en conjunto).
CAMPOS = [
    "es_factura", "emisor", "identificacion_fiscal", "numero", "fecha", "moneda",
    "items", "descuento", "subtotal", "impuesto", "total",
]
TOLERANCIA = Decimal("0.01")


def comparar(obtenido: dict, esperado: dict) -> list[str]:
    """Devuelve la lista de campos de CAMPOS que NO coinciden.

    `obtenido` es `objeto.model_dump(mode="json")`: fechas como "2026-11-03", Decimals como str.
    `esperado` viene del JSONL: importes como números, `null` donde no hay dato.

    TODO 2.5 — Decide y escribe cómo se compara cada campo. Sugerencia:
      - es_factura, numero, fecha, moneda: exactos (cuidado con None vs "").
      - descuento, subtotal, impuesto, total: |a - b| <= TOLERANCIA. Convierte ambos con Decimal(str(x)).
        ¿Qué haces si uno es None y el otro 0?
      - emisor: compara normalizar(a) == normalizar(b).
      - identificacion_fiscal: ¿exacto o sin guiones/espacios?
      - items: misma cantidad de items y mismos cantidad y precio_unitario, en orden. La descripción no cuenta.
    Escribe funciones pequeñas (iguales_importe, iguales_items...) y úsalas aquí.
    """
    raise NotImplementedError("TODO 2.5")


async def evaluar_caso(
    cliente: LLMClient, caso: dict, prompt: str, schema, semaforo: asyncio.Semaphore, pausa_s: float
) -> dict:
    fila = {"id": caso["id"], "valido": False, "ok": 0, "total_campos": len(CAMPOS),
            "fallos": "", "tokens": 0, "ms": 0, "crudo": None}
    async with semaforo:
        try:
            with Cronometro() as c:
                r = await cliente.chat_structured(
                    [Message(role="user", content=prompt.format(texto=caso["texto"]))], schema
                )
            obtenido = r.objeto.model_dump(mode="json")
            fallos = comparar(obtenido, caso["esperado"])
            fila.update(valido=True, ok=len(CAMPOS) - len(fallos), fallos=", ".join(fallos),
                        tokens=r.tokens_in + r.tokens_out, ms=round(c.ms), crudo=r.crudo)
        except RespuestaInvalida as e:
            errores = "; ".join(f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.error.errors())
            fila.update(fallos=f"NO VALIDA → {errores}", tokens=e.tokens_in + e.tokens_out, crudo=e.crudo)
        except ErrorProveedor as e:
            fila.update(fallos=f"ERROR PROVEEDOR → {e}")
        await asyncio.sleep(pausa_s)  # dentro del semáforo: espacia las llamadas
    marca = "✓" if fila["valido"] and not fila["fallos"] else "✗"
    print(f"{marca} caso {caso['id']:>2}  {fila['ok']}/{fila['total_campos']}  {fila['fallos'][:90]}")
    return fila


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--proveedor", choices=["ollama", "gemini"], default="gemini")
    parser.add_argument("--modelo")
    parser.add_argument("--prompt", type=Path, default=RAIZ / "prompts" / "v0.txt")
    parser.add_argument("--schema", default="Factura", help="nombre de la clase en schemas.py")
    parser.add_argument("--casos", type=int, nargs="*", help="ids de casos (por defecto todos)")
    parser.add_argument("--concurrencia", type=int, help="llamadas simultáneas (por defecto 2 Gemini, 1 Ollama)")
    args = parser.parse_args()

    prompt = args.prompt.read_text(encoding="utf-8")
    if prompt.startswith("TODO"):
        raise SystemExit(f"{args.prompt} todavía es un TODO.")
    if "{texto}" not in prompt:
        raise SystemExit(f"{args.prompt} no tiene el marcador {{texto}}.")
    schema = getattr(schemas, args.schema)

    cliente = crear_cliente(args.proveedor, args.modelo)
    es_gemini = args.proveedor == "gemini"
    semaforo = asyncio.Semaphore(args.concurrencia or (2 if es_gemini else 1))
    pausa = settings.gemini_pausa_s if es_gemini else 0
    casos = cargar_casos(ids=args.casos)

    print(f"Evaluando {len(casos)} casos · {cliente.modelo} · {args.prompt.name} · {args.schema}\n")
    with Cronometro() as reloj:
        filas = await asyncio.gather(*(evaluar_caso(cliente, c, prompt, schema, semaforo, pausa) for c in casos))
    filas.sort(key=lambda f: f["id"])

    print()
    imprimir_tabla(filas, ["id", "valido", "ok", "total_campos", "tokens", "ms", "fallos"])
    campos_ok = sum(f["ok"] for f in filas)
    campos_tot = sum(f["total_campos"] for f in filas)
    validos = sum(f["valido"] for f in filas)
    tokens = sum(f["tokens"] for f in filas)
    print(
        f"\nTOTAL: {100 * campos_ok / campos_tot:.0f} % de campos correctos · "
        f"{validos}/{len(filas)} válidos · tokens: {tokens:,} · {reloj.ms / 1000:.0f} s".replace(",", " ")
    )
    nombre = f"{args.proveedor}-{cliente.modelo.split('/')[-1]}-{args.prompt.stem}"
    print(f"Guardado en {guardar_corrida(nombre, filas)}")


if __name__ == "__main__":
    asyncio.run(main())
