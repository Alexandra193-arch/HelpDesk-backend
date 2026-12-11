from sqlalchemy import Column, Integer, String, Enum
from app.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id_usuario = Column(
        Integer, primary_key=True, autoincrement=True
    )
    nombre = Column(String(100), nullable=False)
    correo = Column(String(150), unique=True, nullable=False)
    contrasena_hash = Column(String(255), nullable=False)

    rol = Column(
        Enum("ADMIN", "TECNICO", "SOLICITANTE"),
        nullable=False,
        default="SOLICITANTE"
    )