from getpass import getpass

from app.database import SessionLocal
from app.models.usuario import Usuario
from app.core.security import hash_password


def crear_admin():
    db = SessionLocal()

    try:
        correo = "admin@example.com"

        existente = db.query(Usuario).filter(
            Usuario.correo == correo
        ).first()

        if existente:
            print("El correo ya esta registrado")
            return

        contrasena = getpass("Contrasena del administrador: ")

        if len(contrasena) < 8:
            print("La contrasena debe tener minimo 8 caracteres")
            return

        administrador = Usuario(
            nombre="Administrador HelpDesk",
            correo=correo,
            contrasena_hash=hash_password(contrasena),
            rol="ADMIN"
        )

        db.add(administrador)
        db.commit()

        print("ADMINISTRADOR CREADO CORRECTAMENTE")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    crear_admin()