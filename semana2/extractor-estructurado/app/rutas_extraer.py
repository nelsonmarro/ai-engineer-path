"""Endpoint POST /extraer (día 5, paso 3). (Hecho.)

Para activarlo, en app/main.py de tu plantilla:

    from app.rutas_extraer import router as router_extraer
    app.include_router(router_extraer)

Tres tipos de fallo, tres respuestas:
  - entrada inválida (texto vacío)            → 422 automático de FastAPI
  - el modelo no logró una factura válida     → 422 con los errores del último intento
  - el proveedor no respondió                 → 502 (quien llama puede reintentar más tarde)
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.extractor import ExtraccionFallida, ResultadoExtraccion, extraer
from app.llm.base import ErrorProveedor, LLMClient
from app.llm.factory import get_llm_client

router = APIRouter(tags=["extractor"])

MAX_INTENTOS = 3


class PeticionExtraer(BaseModel):
    texto: str = Field(min_length=1, max_length=20_000)


@router.post("/extraer", response_model=ResultadoExtraccion)
async def extraer_factura(
    peticion: PeticionExtraer, cliente: Annotated[LLMClient, Depends(get_llm_client)]
) -> ResultadoExtraccion:
    try:
        return await extraer(peticion.texto, cliente, max_intentos=MAX_INTENTOS)
    except ExtraccionFallida as e:
        raise HTTPException(
            status_code=422,
            detail={"mensaje": "El modelo no devolvió una factura válida", "intentos": e.intentos, "errores": e.errores},
        ) from e
    except ErrorProveedor as e:
        raise HTTPException(status_code=502, detail=f"El proveedor del modelo falló: {e}") from e
