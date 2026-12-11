from sqlalchemy import (
    Column, Integer, String, Text,
    Enum, ForeignKey, DateTime, func
)

from app.database import Base


class Solicitud(Base):
    __tablename__ = "solicitudes"

    id_solicitud = Column(
        Integer, primary_key=True, autoincrement=True
    )

    asunto = Column(String(150), nullable=False)
    descripcion = Column(Text, nullable=False)

    prioridad = Column(
        Enum("BAJA", "MEDIA", "ALTA"),
        nullable=False,
        default="MEDIA"
    )

    estado = Column(
        Enum("ABIERTA", "EN ATENCIÓN", "CERRADA"),
        nullable=False,
        default="ABIERTA"
    )

    solicitante_id = Column(
        Integer,
        ForeignKey("usuarios.id_usuario"),
        nullable=False
    )

    tecnico_id = Column(
        Integer,
        ForeignKey("usuarios.id_usuario"),
        nullable=True
    )

    fecha_creacion = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )