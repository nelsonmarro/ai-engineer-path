"""Día 3 — Ejercicio 3.2: tipar el resultado y calcular el costo.

Hecho: los precios (inventados) y `Medicion`, que es lo que devuelve `medir()` en comparar.py.
Tuyo:  `ResultadoLLM` y `costo_usd`.

Comprueba los tipos con:  uv run --with mypy mypy modelos.py comparar.py
"""

from dataclasses import dataclass

# USD por MILLÓN de tokens: (entrada, salida). Inventados para el ejercicio.
# Fíjate en que la salida cuesta varias veces más que la entrada: es lo habitual.
PRECIOS_USD_POR_MILLON: dict[str, tuple[float, float]] = {
    "models/gemini-3.5-flash-lite": (0.30, 2.50),
    "qwen3.5:4b": (0.0, 0.0),  # local: pagas la luz, no los tokens
}


# TODO 3.2 — Define la @dataclass `ResultadoLLM` con los campos que devolvían tus dicts
# del día 1: pregunta, modelo, tokens_in, tokens_out, latencia_ms y texto.
#   - Usa type hints en cada campo. ¿`texto` puede ser None? (mira qué devuelve Gemini)
#   - Ollama devolvía además `servidor_ms` y `carga_ms`. Gemini no. ¿Cómo haces un campo
#     opcional con valor por defecto? (Ojo: en una dataclass los campos con valor por
#     defecto van DESPUÉS de los que no tienen.)
@dataclass
class ResultadoLLM:
    pass


def costo_usd(resultado: ResultadoLLM, precio_entrada_por_millon: float, precio_salida_por_millon: float) -> float:
    """TODO 3.2 — Costo en USD de una llamada.

    Recuerda: los precios son por MILLÓN de tokens. Un número como 1_000_000 se lee mejor con guiones bajos.
    """
    raise NotImplementedError("TODO 3.2: costo_usd")


def costo_segun_modelo(resultado: ResultadoLLM) -> float:
    """Busca los precios del modelo y calcula el costo. Modelo desconocido → 0. (Hecho.)"""
    entrada, salida = PRECIOS_USD_POR_MILLON.get(resultado.modelo, (0.0, 0.0))
    return costo_usd(resultado, entrada, salida)


@dataclass
class Medicion:
    """Lo que devuelve `medir()`: la última llamada + estadísticas de las repeticiones. (Hecho.)"""

    resultado: ResultadoLLM
    mediana_ms: float
    min_ms: float
    max_ms: float

    @property
    def ms_por_token(self) -> float:
        tokens = self.resultado.tokens_out or 1
        return self.mediana_ms / tokens

    @property
    def costo_usd(self) -> float:
        return costo_segun_modelo(self.resultado)
