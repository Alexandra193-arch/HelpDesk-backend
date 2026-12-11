from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal


class UsuarioCrear(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    correo: EmailStr
    contrasena: str = Field(min_length=8, max_length=128)


class UsuarioRespuesta(BaseModel):
    id_usuario: int
    nombre: str
    correo: EmailStr
    rol: Literal["ADMIN", "TECNICO", "SOLICITANTE"]

    model_config = ConfigDict(from_attributes=True)


class UsuarioLogin(BaseModel):
    correo: EmailStr
    contrasena: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"