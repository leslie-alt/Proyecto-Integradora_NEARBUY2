"""
[MODIFICADO] pedido_service.py
- NUEVO: list_pedidos_admin ahora acepta filtro opcional por estatus
- NUEVO: update_estatus_pedido para cambiar solo el estatus de un pedido
- El resto de funciones NO se modifican
"""

from uuid import UUID
from datetime import date
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from postgrest import CountMethod
from app.core.supabase_client import get_supabase_admin_client


# Todas las operaciones usan admin client porque el JWT del frontend
# es el propio de la app, no el de Supabase Auth.
# La autenticación se valida en la capa de routes con Depends(security).
def _table_admin():
    sb = get_supabase_admin_client()
    return sb.table("pedidos")


async def list_pedidos(jwt: str = None, skip: int = 0, limit: int = 100):
    try:
        res = _table_admin().select("*", count=CountMethod.exact).range(skip, skip + limit - 1).execute()
        return {"data": {"items": res.data or [], "total": res.count or 0}, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al mostrar los registros {e}"}


async def list_pedidos_admin(skip: int = 0, limit: int = 100, estatus: str = None):
    """MODIFICADO: Ahora acepta filtro opcional por estatus"""
    try:
        query = _table_admin().select("*", count=CountMethod.exact)
        if estatus:
            query = query.eq("estatus", estatus)
        res = query.order("fecha_creacion", desc=True).range(skip, skip + limit - 1).execute()
        return {"data": {"items": res.data or [], "total": res.count or 0}, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al mostrar los registros {e}"}


async def get_pedido(pedido_id: int, jwt: str = None):
    try:
        res = _table_admin().select("*").eq("id", str(pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Pedido no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al obtener el pedido {e}"}


async def get_pedido_admin(pedido_id: int):
    """NUEVO: Obtener pedido sin RLS (para el POS que necesita ver pedidos de clientes)"""
    try:
        res = _table_admin().select("*").eq("id", str(pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Pedido no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al obtener el pedido {e}"}


async def create_pedido(datos: dict, jwt: str = None):
    try:
        if not datos:
            return {"data": None, "error": "Error al crear el pedido: datos vacíos"}
        datos = jsonable_encoder(datos)
        res = _table_admin().insert(datos).execute()
        return {"data": res.data[0] if res.data else None, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al crear el pedido {e}"}


async def update_pedido(pedido_id: int, datos: dict, jwt: str = None):
    try:
        if not datos:
            return {"data": None, "error": "Error al actualizar el pedido: datos vacíos"}
        datos = jsonable_encoder(datos)
        res = _table_admin().update(datos).eq("id", str(pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Pedido no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al actualizar el pedido {e}"}


async def update_estatus_pedido(pedido_id: int, estatus: str):
    """
    NUEVO: Actualiza solo el estatus de un pedido usando admin client.
    Se usa admin client porque el empleado del POS necesita cambiar pedidos de otros usuarios.
    """
    try:
        res = _table_admin().update({"estatus": estatus}).eq("id", str(pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Pedido no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al actualizar estatus del pedido {e}"}


async def delete_pedido(pedido_id: int, jwt: str = None):
    try:
        res = _table_admin().delete().eq("id", str(pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Pedido no encontrado o no se pudo eliminar"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al eliminar el pedido {e}"}