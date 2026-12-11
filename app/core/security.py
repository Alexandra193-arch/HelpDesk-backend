from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import settings


password_hash = PasswordHash.recommended()


def hash_password(contrasena: str) -> str:
    return password_hash.hash(contrasena)


def verify_password(
    contrasena: str,
    contrasena_hash: str
) -> bool:
    return password_hash.verify(
        contrasena,
        contrasena_hash
    )


def create_access_token(data: dict) -> str:
    datos = data.copy()

    expiracion = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    datos.update({"exp": expiracion})

    return jwt.encode(
        datos,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


def decode_access_token(token: str) -> dict:
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
        options={"require": ["exp", "sub"]}
    )