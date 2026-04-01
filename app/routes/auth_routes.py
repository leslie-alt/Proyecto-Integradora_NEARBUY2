from fastapi import APIRouter
from app.models.perfil import LoginIn, perfilCreate, perfilOut
from app.services.auth_service import authenticate_user, register_new_user

router = APIRouter(prefix="/auth", tags=["Autenticación"])

@router.post("/login")
def login(body: LoginIn):
    # Solo llamamos al servicio
    return authenticate_user(body.nombre_usuario, body.contrasena)

@router.post("/register") # Quitamos el response_model estricto
def register(body: perfilCreate):
    return register_new_user(body.model_dump())