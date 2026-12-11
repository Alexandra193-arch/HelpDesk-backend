from fastapi import FastAPI
from app.routers import auth, usuarios, solicitudes


app = FastAPI(
    title="HelpDesk API",
    description="Sistema de gestion de soporte tecnico",
    version="1.0.0"
)


app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(solicitudes.router)


@app.get("/")
def inicio():
    return {
        "mensaje": "Bienvenido a HelpDesk",
        "estado": "API funcionando"
    }