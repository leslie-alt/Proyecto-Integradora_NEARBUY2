from uuid import UUID
from fastapi import HTTPException, status
from fastapi.encoders import jsonable_encoder
from postgrest import CountMethod
from app.core.supabase_client import get_supabase_client, get_supabase_client_for_user, get_supabase_admin_client

# SELECT público
def _table():
    sb = get_supabase_client()
    return sb.table("perfiles")

# UPDATE solo dueño
def _table_auth(jwt: str):
    sb = get_supabase_client_for_user(jwt)
    return sb.table("perfiles")

# DELETE solo admin
def _table_admin():
    sb = get_supabase_admin_client()
    return sb.table("perfiles")


def list_perfil(skip: int = 0, limit: int = 100) -> dict:
    try:
        res = _table().select("*", count=CountMethod.exact).range(skip, skip + limit - 1).execute()
        return {"items": res.data or [], "total": res.count or 0}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error al mostrar los perfiles: {e}")

def get_perfil(perfil_id: UUID) -> dict:
    try:
        res = _table().select("*").eq("id", str(perfil_id)).execute()
        if not res.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="perfil no encontrado")
        return res.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error al obtener el perfil: {e}")

def create_perfil(datos: dict) -> dict:
    try:
        if not datos:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Datos de perfil requeridos")
        payload = jsonable_encoder(datos)
        res = _table_admin().insert(payload).execute()
        if not res.data:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="No fue posible crear el perfil")
        return res.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error al crear el perfil: {e}")


def update_perfil(perfil_id: UUID, datos: dict, jwt: str) -> dict:
    try:
        payload = {key: value for key, value in jsonable_encoder(datos).items() if value is not None and key != "id"}
        if not payload:
            raise HTTPException(status_code=400, detail="Datos de actualización requeridos")
        
        # Si cambia nombre_usuario, actualizar email en auth.users también
        if "nombre_usuario" in payload:
            admin = get_supabase_admin_client()
            new_email = f"{payload['nombre_usuario'].replace(' ', '').lower()}@nearbuy.com"
            admin.auth.admin.update_user_by_id(str(perfil_id), {"email": new_email})
        
        res = _table_admin().update(payload).eq("id", str(perfil_id)).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail="perfil no encontrado")
        return res.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el perfil: {e}")

def delete_perfil(perfil_id: UUID) -> dict:
    try:
        res = _table_admin().delete().eq("id", str(perfil_id)).execute()
        if not res.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="perfil no encontrado")
        return res.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error al eliminar el perfil: {e}")