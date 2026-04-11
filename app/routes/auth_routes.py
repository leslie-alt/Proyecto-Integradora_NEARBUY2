from fastapi import APIRouter
from app.models.perfil import LoginIn, perfilCreate, perfilOut
from app.services.auth_service import authenticate_user, register_new_user, delete_user
from fastapi import Path

router = APIRouter(prefix="/auth", tags=["Autenticación"])

@router.post("/login")
def login(body: LoginIn):
    # Solo llamamos al servicio
    return authenticate_user(body.nombre_usuario, body.contrasena)

@router.post("/register") # Quitamos el response_model estricto
def register(body: perfilCreate):
    return register_new_user(body.model_dump())

@router.delete("/usuario/{user_id}")
def eliminar_usuario(user_id: str = Path(...)):
    return delete_user(user_id)