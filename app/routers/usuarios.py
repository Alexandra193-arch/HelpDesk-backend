from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCrear, UsuarioRespuesta
from app.core.security import hash_password
from app.core.dependencies import (
    get_current_user,
    require_role
)


router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"]
)


@router.get("/me", response_model=UsuarioRespuesta)
def mi_perfil(
    usuario: Usuario = Depends(get_current_user)
):
    return usuario


@router.get("", response_model=list[UsuarioRespuesta])
def listar_usuarios(
    db: Session = Depends(get_db),
    admin: Usuario = Depends(require_role("ADMIN"))
):
    return db.query(Usuario).all()


@router.post(
    "/tecnicos",
    response_model=UsuarioRespuesta,
    status_code=201
)
def crear_tecnico(
    datos: UsuarioCrear,
    db: Session = Depends(get_db),
    admin: Usuario = Depends(require_role("ADMIN"))
):
    existente = db.query(Usuario).filter(
        Usuario.correo == datos.correo
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="El correo ya esta registrado"
        )

    tecnico = Usuario(
        nombre=datos.nombre,
        correo=datos.correo,
        contrasena_hash=hash_password(datos.contrasena),
        rol="TECNICO"
    )

    db.add(tecnico)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="El correo ya esta registrado"
        )

    db.refresh(tecnico)

    return tecnico