import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import bcrypt
from fastapi import HTTPException, status
from jose import jwt


ALGORITMO = "HS256"
MINUTOS_EXPIRACION_TOKEN = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))


def hash_password(contrasena: str) -> str:
    sal = bcrypt.gensalt()
    return bcrypt.hashpw(contrasena.encode("utf-8"), sal).decode("utf-8")


def verify_password(contrasena: str, hash_contrasena: str) -> bool:
    try:
        return bcrypt.checkpw(contrasena.encode("utf-8"), hash_contrasena.encode("utf-8"))
    except (TypeError, ValueError):
        return False


def create_access_token(
    datos: Dict[str, Any],
    duracion_expiracion: Optional[timedelta] = None,
) -> str:
    clave_secreta = os.getenv("SECRET_KEY")
    if not clave_secreta:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="La variable de entorno SECRET_KEY no está configurada.",
        )

    carga = datos.copy()
    carga["exp"] = datetime.now(timezone.utc) + (
        duracion_expiracion or timedelta(minutes=15)
    )
    return jwt.encode(carga, clave_secreta, algorithm=ALGORITMO)
