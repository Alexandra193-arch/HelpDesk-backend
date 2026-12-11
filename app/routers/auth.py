from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.usuario import (
    UsuarioCrear,
    UsuarioRespuesta,
    Token
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Autenticación"]
)


@router.post(
    "/register",
    response_model=UsuarioRespuesta,
    status_code=201
)
def registrar_usuario(
    datos: UsuarioCrear,
    db: Session = Depends(get_db)
):
    existente = db.query(Usuario).filter(
        Usuario.correo == datos.correo
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="El correo ya está registrado"
        )

    usuario = Usuario(
        nombre=datos.nombre,
        correo=datos.correo,
        contrasena_hash=hash_password(
            datos.contrasena
        ),
        rol="SOLICITANTE"
    )

    db.add(usuario)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="El correo ya está registrado"
        )

    db.refresh(usuario)

    return usuario


@router.post("/login", response_model=Token)
def iniciar_sesion(
    datos: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    usuario = db.query(Usuario).filter(
        Usuario.correo == datos.username
    ).first()

    if not usuario or not verify_password(
        datos.password,
        usuario.contrasena_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = create_access_token({
        "sub": str(usuario.id_usuario),
        "rol": usuario.rol
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }