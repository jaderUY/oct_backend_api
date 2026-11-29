"""Compatibility exports for clients still importing the original Spanish schemas."""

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

__all__ = [
    "RecetaActualizar",
    "RecetaCrear",
    "SolicitudCambioPerfil",
    "SolicitudDispositivo",
    "SolicitudUsuario",
    "Token",
    "UsuarioLogin",
    "UsuarioRegistro",
]
