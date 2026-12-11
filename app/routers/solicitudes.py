from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario
from app.models.solicitud import Solicitud
from app.schemas.solicitud import (
    SolicitudCrear,
    SolicitudRespuesta,
    SolicitudAsignar,
    SolicitudActualizarEstado
)
from app.core.dependencies import require_role, get_current_user
from typing import Literal


router = APIRouter(
    prefix="/solicitudes",
    tags=["Solicitudes"]
)


# Crear solicitud
@router.post(
    "",
    response_model=SolicitudRespuesta,
    status_code=201
)
def crear_solicitud(
    datos: SolicitudCrear,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role("SOLICITANTE"))
):
    solicitud = Solicitud(
        asunto=datos.asunto,
        descripcion=datos.descripcion,
        prioridad=datos.prioridad,
        estado="ABIERTA",
        solicitante_id=usuario.id_usuario,
        tecnico_id=None
    )

    db.add(solicitud)
    db.commit()
    db.refresh(solicitud)

    return solicitud


# Consultar solicitudes propias
@router.get(
    "/mis-solicitudes",
    response_model=list[SolicitudRespuesta]
)
def mis_solicitudes(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(require_role("SOLICITANTE"))
):
    return db.query(Solicitud).filter(
        Solicitud.solicitante_id == usuario.id_usuario
    ).all()


# Asignar solicitud a un tecnico
@router.patch(
    "/{id_solicitud}/asignar",
    response_model=SolicitudRespuesta
)
def asignar_tecnico(
    id_solicitud: int,
    datos: SolicitudAsignar,
    db: Session = Depends(get_db),
    admin: Usuario = Depends(require_role("ADMIN"))
):
    solicitud = db.get(Solicitud, id_solicitud)

    if solicitud is None:
        raise HTTPException(
            status_code=404,
            detail="Solicitud no encontrada"
        )

    tecnico = db.get(Usuario, datos.tecnico_id)

    if tecnico is None or tecnico.rol != "TECNICO":
        raise HTTPException(
            status_code=400,
            detail="El usuario seleccionado no es un tecnico valido"
        )

    if solicitud.estado == "CERRADA":
        raise HTTPException(
            status_code=400,
            detail="No se puede asignar una solicitud cerrada"
        )

    solicitud.tecnico_id = tecnico.id_usuario

    db.commit()
    db.refresh(solicitud)

    return solicitud


# Consultar solicitudes asignadas al tecnico
@router.get(
    "/asignadas",
    response_model=list[SolicitudRespuesta]
)
def solicitudes_asignadas(
    db: Session = Depends(get_db),
    tecnico: Usuario = Depends(require_role("TECNICO"))
):
    return db.query(Solicitud).filter(
        Solicitud.tecnico_id == tecnico.id_usuario
    ).all()



# Actualizar estado de una solicitud
@router.patch(
    "/{id_solicitud}/estado",
    response_model=SolicitudRespuesta
)
def actualizar_estado(
    id_solicitud: int,
    datos: SolicitudActualizarEstado,
    db: Session = Depends(get_db),
    tecnico: Usuario = Depends(require_role("TECNICO"))
):
    solicitud = db.query(Solicitud).filter(
        Solicitud.id_solicitud == id_solicitud,
        Solicitud.tecnico_id == tecnico.id_usuario
    ).with_for_update().first()

    if solicitud is None:
        raise HTTPException(
            status_code=404,
            detail="Solicitud asignada no encontrada"
        )

    transiciones = {
        "ABIERTA": ["EN ATENCIÓN"],
        "EN ATENCIÓN": ["CERRADA"],
        "CERRADA": []
    }

    if datos.estado not in transiciones[solicitud.estado]:
        raise HTTPException(
            status_code=400,
            detail="Cambio de estado no permitido"
        )

    solicitud.estado = datos.estado

    db.commit()
    db.refresh(solicitud)

    return solicitud



# Consultar y filtrar solicitudes
@router.get(
    "",
    response_model=list[SolicitudRespuesta]
)
def consultar_solicitudes(
    estado: Literal[
        "ABIERTA", "EN ATENCIÓN", "CERRADA"
    ] | None = None,
    prioridad: Literal[
        "BAJA", "MEDIA", "ALTA"
    ] | None = None,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(get_current_user)
):
    consulta = db.query(Solicitud)

    # Restringir informacion segun el rol
    if usuario.rol == "SOLICITANTE":
        consulta = consulta.filter(
            Solicitud.solicitante_id == usuario.id_usuario
        )

    elif usuario.rol == "TECNICO":
        consulta = consulta.filter(
            Solicitud.tecnico_id == usuario.id_usuario
        )

    elif usuario.rol != "ADMIN":
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos"
        )

    # Filtrar por estado
    if estado is not None:
        consulta = consulta.filter(
            Solicitud.estado == estado
        )

    # Filtrar por prioridad
    if prioridad is not None:
        consulta = consulta.filter(
            Solicitud.prioridad == prioridad
        )

    return consulta.all()

