from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jwt.exceptions import InvalidTokenError

from app.database import get_db
from app.models.usuario import Usuario
from app.core.security import decode_access_token


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    error = HTTPException(
        status_code=401,
        detail="Token invalido o expirado",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        datos = decode_access_token(token)
        usuario_id = int(datos["sub"])

    except (InvalidTokenError, ValueError, TypeError, KeyError):
        raise error

    usuario = db.get(Usuario, usuario_id)

    if usuario is None:
        raise error

    return usuario


def require_role(*roles):

    def verificar_rol(
        usuario: Usuario = Depends(get_current_user)
    ):
        if usuario.rol not in roles:
            raise HTTPException(
                status_code=403,
                detail="No tienes permisos para esta operacion"
            )

        return usuario

    return verificar_rol