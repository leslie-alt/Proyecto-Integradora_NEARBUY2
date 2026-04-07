"""
[MODIFICADO] pedido_service.py
- NUEVO: list_pedidos_por_usuario — filtra pedidos por id_usuario
- EXISTENTE: list_pedidos_admin con filtro por estatus
- EXISTENTE: update_estatus_pedido
- El resto de funciones NO se modifican
"""

from uuid import UUID
from datetime import date
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from postgrest import CountMethod
from app.core.supabase_client import get_supabase_admin_client


def _table_admin():
    sb = get_supabase_admin_client()
    return sb.table("pedidos")


# ======================================================
# NUEVO: Listar pedidos por usuario (para "Mis Pedidos")
# ======================================================
async def list_pedidos_por_usuario(id_usuario: str, skip: int = 0, limit: int = 100):
    """Filtra pedidos por id_usuario. Usa admin client."""
    try:
        res = (
            _table_admin()
            .select("*", count=CountMethod.exact)
            .eq("id_usuario", id_usuario)
            .order("fecha_creacion", desc=True)
            .range(skip, skip + limit - 1)
            .execute()
        )
        return {"data": {"items": res.data or [], "total": res.count or 0}, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al listar pedidos del usuario: {e}"}


# ======================================================
# FUNCIONES EXISTENTES (SIN CAMBIOS)
# ======================================================

async def list_pedidos(jwt: str = None, skip: int = 0, limit: int = 100):
    try:
        res = _table_admin().select("*", count=CountMethod.exact).range(skip, skip + limit - 1).execute()
        return {"data": {"items": res.data or [], "total": res.count or 0}, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al mostrar los registros {e}"}


async def list_pedidos_admin(skip: int = 0, limit: int = 100, estatus: str = None):
    try:
        query = _table_admin().select(
        "*, perfiles!pedidos_id_usuario_fkey(id, nombre_usuario, telefono)",
        count=CountMethod.exact
        )
        if estatus:
            query = query.eq("estatus", estatus)
        res = query.order("fecha_creacion", desc=True).range(skip, skip + limit - 1).execute()

        items = []
        for p in (res.data or []):
            perfil = p.pop("perfiles", {}) or {}
            p["cliente_nombre"] = perfil.get("nombre_usuario") or "Cliente desconocido"
            p["cliente_telefono"] = perfil.get("telefono") or ""
            items.append(p)

        return {"data": {"items": items, "total": res.count or 0}, "error": None}
    #except Exception as e:
     #   return {"data": None, "error": f"Error al mostrar los registros {e}"}
    except Exception as e:
        import traceback
        traceback.print_exc()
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
    try:
        res = _table_admin().select(
            "*, perfiles!pedidos_id_usuario_fkey(id, nombre_usuario, telefono)"
        ).eq("id", str(pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Pedido no encontrado"}
        p = res.data[0]
        perfil = p.pop("perfiles", {}) or {}
        p["cliente_nombre"] = perfil.get("nombre_usuario") or "Cliente desconocido"
        p["cliente_telefono"] = perfil.get("telefono") or ""
        return {"data": p, "error": None}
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
    Actualiza solo el estatus de un pedido usando admin client.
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