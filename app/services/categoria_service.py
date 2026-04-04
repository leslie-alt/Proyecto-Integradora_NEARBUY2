"""
[MODIFICADO] categoria_service.py
- FIX: Escritura (create, update, delete) ahora usa admin client (service_role_key)
       en vez de get_supabase_client_for_user(jwt) que fallaba porque el JWT
       que envía el frontend es el propio de la app, no el de Supabase Auth.
- La autenticación ya se valida en la capa de routes con Depends(security).
- Lectura sigue siendo pública con anon key.
"""

from uuid import UUID
from datetime import date
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from postgrest import CountMethod
from app.core.supabase_client import get_supabase_client, get_supabase_admin_client

# Lectura pública (anon key)
def _table():
    sb = get_supabase_client()
    return sb.table("categorias")

# Escritura con admin client (bypass RLS)
def _table_write():
    sb = get_supabase_admin_client()
    return sb.table("categorias")


async def list_categoria(skip: int = 0, limit: int = 100):
    try:
        res = _table().select("*", count=CountMethod.exact).range(skip, skip + limit - 1).execute()
        return {"data": {"items": res.data or [], "total": res.count or 0}, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al mostrar los registros {str(e)}"}

async def get_categoria(categoria_id: int):
    try:
        res = _table().select("*").eq("id", str(categoria_id)).execute()
        if not res.data:
            return {"data": None, "error": "Categoría no encontrada"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al obtener la categoria: {e}"}

async def create_categoria(datos: dict, jwt: str = None):
    """FIX: Usa admin client. El parámetro jwt se mantiene por compatibilidad con las routes."""
    try:
        if not datos:
            raise HTTPException(status_code=400, detail="Los datos de la categoría no pueden estar vacíos")
        datos_json = jsonable_encoder(datos)
        res = _table_write().insert(datos_json).execute()
        if not res.data:
            raise HTTPException(status_code=400, detail="La base de datos no devolvió datos tras la inserción")
        return res.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear la categoría: {str(e)}")

async def update_categoria(categoria_id: int, datos: dict, jwt: str = None):
    """FIX: Usa admin client."""
    try:
        if not datos:
            raise HTTPException(status_code=500, detail="Error al actualizar la categoria")
        datos = jsonable_encoder(datos)
        res = _table_write().update(datos).eq("id", str(categoria_id)).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail="Categoria no encontrada")
        return res.data[0] if res.data else None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar la categoria")

async def delete_categoria(categoria_id: int, jwt: str = None):
    """FIX: Usa admin client."""
    try:
        res = _table_write().delete().eq("id", str(categoria_id)).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail="Categoria no encontrada")
        return res.data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar la categoria: {e}")