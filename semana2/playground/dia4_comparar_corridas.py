"""Día 4 — Compara dos corridas guardadas por evaluar.py. (Hecho.)

Te da la última columna de la tabla del día 4: qué casos mejoraron y cuáles empeoraron.

Uso:
    uv run dia4_comparar_corridas.py resultados/...-v1.jsonl resultados/...-v2.jsonl
    uv run dia4_comparar_corridas.py --ultimas 2      # las dos corridas más recientes
"""

import argparse
import json
from pathlib import Path

from datos import RESULTADOS


def cargar(ruta: Path) -> dict[int, dict]:
    with ruta.open(encoding="utf-8") as f:
        return {fila["id"]: fila for fila in map(json.loads, f) if fila}


def resumen(filas: dict[int, dict]) -> str:
    ok = sum(f["ok"] for f in filas.values())
    tot = sum(f["total_campos"] for f in filas.values())
    tokens = sum(f["tokens"] for f in filas.values())
    return f"{100 * ok / tot:.0f} % · {sum(f['valido'] for f in filas.values())}/{len(filas)} válidos · {tokens} tokens"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("rutas", nargs="*", type=Path)
    parser.add_argument("--ultimas", type=int)
    args = parser.parse_args()

    rutas = args.rutas
    if args.ultimas:
        rutas = sorted(p for p in RESULTADOS.glob("*.jsonl") if "json-a-mano" not in p.name)[-args.ultimas:]
    if len(rutas) != 2:
        raise SystemExit("Necesito exactamente dos corridas.")

    antes, despues = cargar(rutas[0]), cargar(rutas[1])
    print(f"antes:   {rutas[0].name}\n         {resumen(antes)}")
    print(f"después: {rutas[1].name}\n         {resumen(despues)}\n")

    mejoraron, empeoraron = [], []
    for id_ in sorted(antes.keys() & despues.keys()):
        delta = despues[id_]["ok"] - antes[id_]["ok"]
        if delta > 0:
            mejoraron.append(f"{id_} (+{delta})")
        elif delta < 0:
            empeoraron.append(f"{id_} ({delta})")
            print(f"caso {id_} empeoró: {antes[id_]['fallos'] or '—'}  →  {despues[id_]['fallos']}")
    print(f"\nmejoraron: {', '.join(mejoraron) or '—'}")
    print(f"empeoraron: {', '.join(empeoraron) or '—'}")


if __name__ == "__main__":
    main()
