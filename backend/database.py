import os
from typing import Any

import certifi
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorClient


NOMBRE_BASE_DATOS = os.getenv("MONGO_DATABASE", "saas_manager")


def create_mongo_client() -> AsyncIOMotorClient:
    uri_mongodb = os.getenv("MONGO_URI")
    if not uri_mongodb:
        raise RuntimeError("La variable de entorno MONGO_URI es obligatoria.")
    return AsyncIOMotorClient(
        uri_mongodb,
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000,
    )


def get_database(solicitud: Request) -> Any:
    base_datos = getattr(solicitud.app.state, "database", None)
    if base_datos is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="La base de datos no está configurada.",
        )
    return base_datos
