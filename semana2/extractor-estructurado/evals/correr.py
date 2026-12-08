"""Reporte de evaluación del extractor (día 5, paso 5). (Hecho.)

El proveedor lo decide la configuración de tu plantilla (variable LLM_PROVIDER):

    LLM_PROVIDER=gemini uv run python -m evals.correr
    LLM_PROVIDER=ollama uv run python -m evals.correr --intentos 1
    LLM_PROVIDER=gemini uv run python -m evals.correr --intentos 3 --pausa 4

Imprime por caso y en total: % de campos correctos, válidos al primer intento / tras
reintento / fallidos, tokens y tiempo. Guarda la corrida en evals/resultados/.
Corre con --intentos 1 y con --intentos 3 y pega las dos tablas en el README.
"""

import argparse
import asyncio
import json
import time
from datetime import datetime
from pathlib import Path

from app.extractor import ExtraccionFallida, extraer
from app.llm.base import ErrorProveedor
from app.llm.factory import get_llm_client
from evals.comparar import CAMPOS, comparar

AQUI = Path(__file__).parent


def cargar_casos() -> list[dict]:
    with (AQUI / "casos.jsonl").open(encoding="utf-8") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


async def correr_caso(cliente, caso: dict, intentos: int) -> dict:
    fila = {"id": caso["id"], "estado": "", "ok": 0, "intentos": 0, "tokens": 0, "ms": 0, "fallos": ""}
    inicio = time.perf_counter()
    try:
        r = await extraer(caso["texto"], cliente, max_intentos=intentos)
        fallos = comparar(r.factura.model_dump(mode="json"), caso["esperado"])
        fila.update(
            estado="1er intento" if r.intentos == 1 else "reintento",
            ok=len(CAMPOS) - len(fallos),
            intentos=r.intentos,
            tokens=r.tokens_in + r.tokens_out,
            fallos=", ".join(fallos),
        )
    except ExtraccionFallida as e:
        fila.update(estado="fallido", intentos=e.intentos, tokens=e.tokens_in + e.tokens_out,
                    fallos=" ".join(e.errores.split())[:120])
    except ErrorProveedor as e:
        fila.update(estado="error proveedor", fallos=str(e)[:120])
    fila["ms"] = round((time.perf_counter() - inicio) * 1000)
    return fila


def imprimir(filas: list[dict]) -> None:
    columnas = ["id", "estado", "ok", "intentos", "tokens", "ms", "fallos"]
    anchos = {c: max(len(c), *(len(str(f[c])) for f in filas)) for c in columnas}
    print(" | ".join(c.ljust(anchos[c]) for c in columnas))
    print("-+-".join("-" * anchos[c] for c in columnas))
    for f in filas:
        print(" | ".join(str(f[c]).ljust(anchos[c]) for c in columnas))


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--intentos", type=int, default=3)
    parser.add_argument("--pausa", type=float, default=0, help="segundos entre casos (Gemini gratis: ~4)")
    parser.add_argument("--casos", type=int, nargs="*")
    args = parser.parse_args()

    cliente = get_llm_client()
    casos = [c for c in cargar_casos() if not args.casos or c["id"] in args.casos]
    modelo = getattr(cliente, "modelo", type(cliente).__name__)
    print(f"{len(casos)} casos · {modelo} · max_intentos={args.intentos}\n")

    inicio = time.perf_counter()
    filas = []
    for caso in casos:  # en serie: más fácil de leer y respeta los límites gratuitos
        fila = await correr_caso(cliente, caso, args.intentos)
        print(f"caso {fila['id']:>2}: {fila['estado']:<15} {fila['ok']}/{len(CAMPOS)}")
        filas.append(fila)
        await asyncio.sleep(args.pausa)

    print()
    imprimir(filas)
    total_campos = len(CAMPOS) * len(filas)
    cuenta = {e: sum(f["estado"] == e for f in filas) for e in ("1er intento", "reintento", "fallido", "error proveedor")}
    print(
        f"\nTOTAL: {100 * sum(f['ok'] for f in filas) / total_campos:.0f} % de campos correctos · "
        f"1er intento {cuenta['1er intento']} · tras reintento {cuenta['reintento']} · "
        f"fallidos {cuenta['fallido']} · errores de proveedor {cuenta['error proveedor']} · "
        f"tokens {sum(f['tokens'] for f in filas)} · {time.perf_counter() - inicio:.0f} s"
    )

    ruta = AQUI / "resultados" / f"{datetime.now():%Y-%m-%d-%H%M%S}-{str(modelo).split('/')[-1]}-i{args.intentos}.jsonl"
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in filas), encoding="utf-8")
    print(f"Guardado en {ruta}")


if __name__ == "__main__":
    asyncio.run(main())
