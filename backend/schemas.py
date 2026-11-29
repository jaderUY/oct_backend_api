from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class SolicitudCambioPerfil(BaseModel):
    id_controlador: str
    nombre_perfil: str
    receta_yaml: Dict[str, Any]
    actualizado_por: str


class SolicitudUsuario(BaseModel):
    id_usuario: str
    nombre: str
    email: str
    rol: Optional[str] = "standard"


class SolicitudDispositivo(BaseModel):
    id_dispositivo: str
    id_usuario: str
    nombre_dispositivo: str
    sistema_operativo: str = "windows 11"
    estado: Optional[str] = "activo"


class UsuarioRegistro(BaseModel):
    id_usuario_registro: str
    nombre: str
    email: str
    contraseña: str
    rol: Optional[str] = "standard"


class UsuarioLogin(BaseModel):
    email: str
    contraseña: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RecetaCrear(BaseModel):
    id_usuario: str
    id_controlador: str
    nombre_receta: str
    prioridad: int = 0
    enabled: bool = True
    condiciones: Dict[str, Any] = Field(default_factory=dict)
    configuracion: Dict[str, Any] = Field(default_factory=dict)


class RecetaActualizar(BaseModel):
    nombre_receta: Optional[str] = None
    prioridad: Optional[int] = None
    enabled: Optional[bool] = None
    condiciones: Optional[Dict[str, Any]] = None
    configuracion: Optional[Dict[str, Any]] = None
