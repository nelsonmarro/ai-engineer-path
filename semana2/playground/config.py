"""Configuración leída de variables de entorno o de `.env`. (Hecho: no es parte del ejercicio.)"""

from typing import Literal

import truststore
from pydantic_settings import BaseSettings, SettingsConfigDict

# Usa los certificados del sistema operativo (lo tenías en la semana 1).
truststore.inject_into_ssl()

Proveedor = Literal["ollama", "gemini"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: str = ""
    gemini_model: str = "models/gemini-3.5-flash-lite"
    gemini_pausa_s: float = 4
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3.5:4b"


settings = Settings()
