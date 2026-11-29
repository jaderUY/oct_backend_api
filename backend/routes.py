import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    WebSocket,
    WebSocketDisconnect,
    status,
)

from backend.database import get_database
from backend.schemas import (
    RecetaActualizar,
    RecetaCrear,
    SolicitudCambioPerfil,
    SolicitudDispositivo,
    SolicitudUsuario,
    Token,
    UsuarioLogin,
    UsuarioRegistro,
)
from backend.security import (
    MINUTOS_EXPIRACION_TOKEN,
    create_access_token,
    hash_password,
    verify_password,
)


registrador = logging.getLogger(__name__)
enrutador = APIRouter()


@enrutador.get("/")
def health_check():
    return {"status": "online", "message": "API pública y abierta funcionando correctamente."}


@enrutador.post("/api/auth/register", tags=["auth"])
async def register_user(datos: UsuarioRegistro, base_datos: Any = Depends(get_database)):
    usuario_existente = await base_datos.users.find_one({"email": datos.email})
    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo electrónico ya está registrado.",
        )

    await base_datos.users.insert_one(
        {
            "id_usuario": datos.id_usuario_registro,
            "nombre": datos.nombre,
            "email": datos.email,
            "password_hash": hash_password(datos.contraseña),
            "rol": datos.rol,
        }
    )
    return {"status": "success", "message": "Usuario registrado exitosamente."}


@enrutador.post("/api/auth/login", response_model=Token, tags=["auth"])
async def login_user(datos: UsuarioLogin, base_datos: Any = Depends(get_database)):
    usuario = await base_datos.users.find_one({"email": datos.email})
    hash_contrasena = usuario.get("password_hash") if usuario else None
    if not hash_contrasena or not verify_password(datos.contraseña, hash_contrasena):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas (email o contraseña inválidos).",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        datos={
            "sub": usuario["id_usuario"],
            "email": usuario["email"],
            "rol": usuario.get("rol", "standard"),
        },
        duracion_expiracion=timedelta(minutes=MINUTOS_EXPIRACION_TOKEN),
    )
    return {"access_token": token, "token_type": "bearer"}


@enrutador.post("/api/users", tags=["users", "devices"])
async def upsert_user(datos: SolicitudUsuario, base_datos: Any = Depends(get_database)):
    await base_datos.users.update_one(
        {"id_usuario": datos.id_usuario},
        {
            "$set": {
                "id_usuario": datos.id_usuario,
                "nombre": datos.nombre,
                "email": datos.email,
                "rol": datos.rol,
                "timestamp": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )
    return {"status": "success", "message": "Usuario registrado o actualizado correctamente."}


@enrutador.get("/api/users/{id_usuario}", tags=["users", "devices"])
async def get_user(id_usuario: str, base_datos: Any = Depends(get_database)):
    usuario = await base_datos.users.find_one({"id_usuario": id_usuario}, {"_id": 0})
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado.")
    return {"status": "success", "data": usuario}


@enrutador.post("/api/devices", tags=["users", "devices"])
async def register_device(
    datos: SolicitudDispositivo,
    base_datos: Any = Depends(get_database),
):
    await base_datos.devices.update_one(
        {"id_dispositivo": datos.id_dispositivo},
        {
            "$set": {
                "id_dispositivo": datos.id_dispositivo,
                "id_usuario": datos.id_usuario,
                "nombre_dispositivo": datos.nombre_dispositivo,
                "sistema_operativo": datos.sistema_operativo,
                "estado": datos.estado,
                "ultimo_registro": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )
    return {"status": "success", "message": "Dispositivo registrado correctamente."}


@enrutador.get("/api/users/{id_usuario}/devices", tags=["users", "devices"])
async def list_user_devices(id_usuario: str, base_datos: Any = Depends(get_database)):
    cursor = base_datos.devices.find({"id_usuario": id_usuario}, {"_id": 0})
    dispositivos = await cursor.to_list(length=100)
    return {"status": "success", "dispositivos": dispositivos}


@enrutador.post("/api/profiles/update", tags=["profiles"])
async def update_profile(
    datos: SolicitudCambioPerfil,
    base_datos: Any = Depends(get_database),
):
    await base_datos.profiles.update_one(
        {"id_controlador": datos.id_controlador},
        {
            "$set": {
                "id_controlador": datos.id_controlador,
                "nombre_perfil": datos.nombre_perfil,
                "receta_yaml": datos.receta_yaml,
                "actualizado_por": datos.actualizado_por,
                "timestamp": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )
    return {"status": "success", "message": "Perfil guardado correctamente en la base de datos."}


@enrutador.get("/api/profiles/{id_controlador}", tags=["profiles"])
async def get_profile(id_controlador: str, base_datos: Any = Depends(get_database)):
    perfil = await base_datos.profiles.find_one(
        {"id_controlador": id_controlador}, {"_id": 0}
    )
    if not perfil:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontró ningún perfil registrado para el controlador: {id_controlador}",
        )
    return {"status": "success", "data": perfil}


@enrutador.post("/api/recipes", status_code=status.HTTP_201_CREATED, tags=["recipes"])
async def create_recipe(datos: RecetaCrear, base_datos: Any = Depends(get_database)):
    id_nueva_receta = str(uuid4())
    documento = {
        "id_receta": id_nueva_receta,
        **datos.model_dump(),
        "actualizado_en": datetime.now(timezone.utc),
    }
    await base_datos.recipes.insert_one(documento)
    documento.pop("_id", None)
    return {"status": "success", "id_receta": id_nueva_receta, "data": documento}


@enrutador.get("/api/recipes", tags=["recipes"])
async def list_recipes(
    id_usuario: Optional[str] = None,
    id_controlador: Optional[str] = None,
    base_datos: Any = Depends(get_database),
):
    filtro: Dict[str, str] = {}
    if id_usuario:
        filtro["id_usuario"] = id_usuario
    if id_controlador:
        filtro["id_controlador"] = id_controlador

    cursor = base_datos.recipes.find(filtro, {"_id": 0}).sort("prioridad", -1)
    recetas = await cursor.to_list(length=200)
    return {"status": "success", "recipes": recetas}


@enrutador.get("/api/recipes/{id_receta}", tags=["recipes"])
async def get_recipe(id_receta: str, base_datos: Any = Depends(get_database)):
    receta = await base_datos.recipes.find_one({"id_receta": id_receta}, {"_id": 0})
    if not receta:
        raise HTTPException(status_code=404, detail="Receta no encontrada.")
    return {"status": "success", "data": receta}


@enrutador.put("/api/recipes/{id_receta}", tags=["recipes"])
async def update_recipe(
    id_receta: str,
    datos: RecetaActualizar,
    base_datos: Any = Depends(get_database),
):
    cambios = datos.model_dump(exclude_none=True)
    if not cambios:
        raise HTTPException(
            status_code=400, detail="No se enviaron campos para actualizar."
        )

    cambios["actualizado_en"] = datetime.now(timezone.utc)
    resultado = await base_datos.recipes.update_one(
        {"id_receta": id_receta}, {"$set": cambios}
    )
    if resultado.matched_count == 0:
        raise HTTPException(status_code=404, detail="Receta no encontrada.")

    receta_actualizada = await base_datos.recipes.find_one(
        {"id_receta": id_receta}, {"_id": 0}
    )
    return {"status": "success", "data": receta_actualizada}


@enrutador.delete("/api/recipes/{id_receta}", tags=["recipes"])
async def delete_recipe(id_receta: str, base_datos: Any = Depends(get_database)):
    resultado = await base_datos.recipes.delete_one({"id_receta": id_receta})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Receta no encontrada.")
    return {"status": "success", "message": "Receta eliminada correctamente."}


@enrutador.websocket("/ws/agent")
async def agent_websocket(conexion_websocket: WebSocket):
    await conexion_websocket.accept()
    try:
        while True:
            datos = await conexion_websocket.receive_json()
            await conexion_websocket.send_json(
                {"status": "acknowledged", "received_data": datos}
            )
    except WebSocketDisconnect:
        registrador.info("El agente remoto se ha desconectado.")
