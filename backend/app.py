from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from backend.database import NOMBRE_BASE_DATOS, create_mongo_client
from backend.routes import enrutador


@asynccontextmanager
async def lifespan(aplicacion: FastAPI) -> AsyncIterator[None]:
    cliente = None
    try:
        try:
            cliente = create_mongo_client()
        except RuntimeError:
            aplicacion.state.database = None
        else:
            aplicacion.state.database = cliente[NOMBRE_BASE_DATOS]
        yield
    finally:
        if cliente is not None:
            cliente.close()


def create_app() -> FastAPI:
    aplicacion = FastAPI(
        title="OS Context Tuner API (oct_backend_api)",
        version="1.0.0",
        description="API para gestionar perfiles, autenticación, dispositivos y recetas.",
        lifespan=lifespan,
    )
    aplicacion.include_router(enrutador)
    return aplicacion


app = create_app()
