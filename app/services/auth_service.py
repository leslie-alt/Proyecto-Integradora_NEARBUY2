from fastapi import HTTPException, status
from fastapi.encoders import jsonable_encoder
from app.services.perfil_service import _table
from app.core.config import config
import jwt
from datetime import datetime, timedelta
from app.core.supabase_client import get_supabase_client, get_supabase_admin_client
from app.core.database import supabase


def authenticate_user(nombre_usuario: str, contrasena: str):
    """
    Verifica credenciales usando Supabase Auth.
    """
    try:
        sb = get_supabase_client()
        
        # 1. Generamos el email ficticio basado en el nombre de usuario
        email_clean = nombre_usuario.replace(" ", "").lower()
        email = f"{email_clean}@nearbuy.com"

        # 2. Intentar login en Supabase Auth usando el email generado
        auth_res = sb.auth.sign_in_with_password({
            "email": email,
            "password": contrasena
        })

        if not auth_res.user:
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

        # 3. Obtenemos el JWT de Supabase — este es el que RLS necesita
        supabase_jwt = auth_res.session.access_token

        # 4. Obtenemos los datos del perfil de nuestra tabla
        res_perfil = _table().select("*").eq("id", str(auth_res.user.id)).execute()
        
        if not res_perfil.data:
            raise HTTPException(status_code=404, detail="Perfil no encontrado en la base de datos")
            
        usuario_completo = res_perfil.data[0]

        # 5. Generamos JWT propio de la app — sin cambios
        payload = {
            "sub": str(usuario_completo["id"]),
            "exp": datetime.utcnow() + timedelta(minutes=config.jwt_expire_minutes),
            "rol": usuario_completo["rol"]
        }
        token = jwt.encode(payload, config.jwt_secret_key, algorithm=config.jwt_algorithm)

        return {
            "access_token": token,           # JWT propio — para validar sesión en la app
            "supabase_token": supabase_jwt,  # JWT de Supabase — para operaciones con RLS
            "token_type": "bearer",
            "perfil": usuario_completo
        }
    except Exception as e:
        error_msg = str(e).lower()
        if "invalid login credentials" in error_msg or "email or phone number" in error_msg:
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"Error en autenticación: {str(e)}")


def register_new_user(datos_perfil: dict):
    try:
        # Usamos el cliente ADMIN para poder confirmar el email automáticamente
        sb_admin = get_supabase_admin_client()
        
        # Generamos el email ficticio basado en el nombre de usuario
        email_clean = datos_perfil['nombre_usuario'].replace(" ", "").lower()
        email = f"{email_clean}@nearbuy.com"
        
        # 1. Registrar al usuario en Supabase Auth con el EMAIL FALSO
        # Esto activa el Trigger de SQL automáticamente para crear el perfil
        auth_res = sb_admin.auth.admin.create_user({
            "email": email,
            "password": datos_perfil["contrasena"],
            "email_confirm": True,
            "user_metadata": {
                "nombre_usuario": datos_perfil["nombre_usuario"],
                "telefono": datos_perfil["telefono"],
                "rol": datos_perfil["rol"]
            }
        })

        if not auth_res.user:
            raise HTTPException(status_code=400, detail="No se pudo crear el usuario en Auth")

        return {
            "id": auth_res.user.id,
            "email": email,
            "mensaje": "Usuario registrado exitosamente"
        }

    except Exception as e:
        error_msg = str(e).lower()
        if "already registered" in error_msg:
            raise HTTPException(status_code=400, detail="Este nombre de usuario ya está registrado.")
        raise HTTPException(status_code=500, detail=f"Error en registro: {str(e)}")