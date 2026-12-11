from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from datetime import datetime


class SolicitudCrear(BaseModel):
    asunto: str = Field(min_length=3, max_length=150)
    descripcion: str = Field(min_length=5, max_length=5000)
    prioridad: Literal["BAJA", "MEDIA", "ALTA"] = "MEDIA"


class SolicitudRespuesta(BaseModel):
    id_solicitud: int
    asunto: str
    descripcion: str
    prioridad: str
    estado: str
    solicitante_id: int
    tecnico_id: int | None = None
    fecha_creacion: datetime

    model_config = ConfigDict(from_attributes=True)


class SolicitudAsignar(BaseModel):
    tecnico_id: int = Field(gt=0)


class SolicitudActualizarEstado(BaseModel):
    estado: Literal["ABIERTA", "EN ATENCIÓN", "CERRADA"]