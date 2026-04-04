"""
[MODIFICADO] producto_service.py
- FIX: Escritura (create, update, delete, update_stock) usa admin client (service_role_key)
       en vez de get_supabase_client_for_user(jwt) que fallaba porque el JWT
       que envía el frontend es el propio de la app, no el de Supabase Auth.
- La autenticación ya se valida en la capa de routes con Depends(security).
- Lectura sigue siendo pública con anon key.
- NUEVO: update_stock_producto para decrementar/incrementar stock.
- Los parámetros jwt se mantienen en la firma por compatibilidad con las routes.
"""

from uuid import UUID
from datetime import date
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from app.core.supabase_client import get_supabase_client, get_supabase_admin_client
from app.core.config import config
from postgrest import CountMethod

# Lectura pública (anon key)
def _table():
    sb = get_supabase_client()
    return sb.table("productos")

# Escritura con admin client (bypass RLS)
def _table_write():
    sb = get_supabase_admin_client()
    return sb.table("productos")


async def list_producto(skip: int = 0, limit: int = 100, id_categoria: int = None):
    try:
        query = _table().select("*", count=CountMethod.exact)
        if id_categoria is not None:
            query = query.eq("id_categoria", str(id_categoria))
        res = query.range(skip, skip + limit - 1).execute()
        return {
            "data": {"items": res.data or [], "total": res.count or 0},
            "error": None
        }
    except Exception as e:
        return {"data": None, "error": f"Error al mostrar los registros {e}"}


async def get_producto(producto_id: int):
    try:
        res = _table().select("*").eq("id", str(producto_id)).execute()
        if not res.data:
            return {"data": None, "error": "Producto no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al obtener el producto {e}"}


async def create_producto(datos: dict, jwt: str = None):
    """FIX: Usa admin client. jwt se mantiene por compatibilidad."""
    try:
        if not datos:
            return {"data": None, "error": "Error al crear el producto: datos vacíos"}
        datos = jsonable_encoder(datos)
        res = _table_write().insert(datos).execute()
        return {"data": res.data[0] if res.data else None, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al crear el producto: {str(e)}"}


async def update_producto(producto_id: int, datos: dict, jwt: str = None):
    """FIX: Usa admin client."""
    try:
        if not datos:
            return {"data": None, "error": "Error al actualizar el producto: datos vacíos"}
        datos = jsonable_encoder(datos)
        res = _table_write().update(datos).eq("id", str(producto_id)).execute()
        if not res.data:
            return {"data": None, "error": "Producto no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al actualizar el producto: {e}"}


async def delete_producto(producto_id: int, jwt: str = None):
    """FIX: Usa admin client."""
    try:
        res = _table_write().delete().eq("id", str(producto_id)).execute()
        if not res.data:
            return {"data": None, "error": "Producto no encontrado"}
        return {"data": {"deleted": True}, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al eliminar el producto: {e}"}


async def update_stock_producto(producto_id: int, cantidad: int, jwt: str = None):
    """
    NUEVO: Actualiza el stock de un producto sumando/restando la cantidad indicada.
    cantidad positiva = incrementar, negativa = decrementar.
    Valida que el stock resultante no sea negativo.
    Usa admin client.
    """
    try:
        # Primero obtenemos el stock actual
        res_actual = _table().select("stock").eq("id", str(producto_id)).execute()
        if not res_actual.data:
            return {"data": None, "error": "Producto no encontrado"}

        stock_actual = res_actual.data[0]["stock"]
        nuevo_stock = stock_actual + cantidad

        if nuevo_stock < 0:
            return {"data": None, "error": f"Stock insuficiente. Stock actual: {stock_actual}, se intentó restar: {abs(cantidad)}"}

        res = _table_write().update({"stock": nuevo_stock}).eq("id", str(producto_id)).execute()
        if not res.data:
            return {"data": None, "error": "No se pudo actualizar el stock"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al actualizar stock: {e}"}