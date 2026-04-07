"""
[MODIFICADO] detalle_pedido_service.py
- NUEVO: list_detalles_por_pedido — filtra detalles por id_pedido
- FIX: Todas las operaciones usan admin client (service_role_key)
- La autenticación se valida en la capa de routes con Depends(security).
"""

from uuid import UUID
from datetime import date
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from postgrest import CountMethod
from app.core.supabase_client import get_supabase_admin_client


def _table():
    sb = get_supabase_admin_client()
    return sb.table("detalle_pedido")


# ======================================================
# NUEVO: Listar detalles por pedidob¡
# ======================================================
async def list_detalles_por_pedido(id_pedido: int):
    try:
        admin = get_supabase_admin_client()
        
        # Primero traer detalles
        res = (
            _table()
            .select("*", count=CountMethod.exact)
            .eq("id_pedido", str(id_pedido))
            .execute()
        )
        items = res.data or []
        
        # Traer nombres de productos por IDs
        ids = [d["id_producto"] for d in items]
        if ids:
            prod_res = admin.table("productos").select("id, nombre, descripcion").in_("id", ids).execute()
            prod_map = {p["id"]: p for p in (prod_res.data or [])}
            for d in items:
                p = prod_map.get(d["id_producto"], {})
                d["nombre_producto"] = p.get("nombre") or p.get("descripcion") or f"Producto #{d['id_producto']}"
        
        return {"data": {"items": items, "total": res.count or 0}, "error": None}
    #except Exception as e:
        #return {"data": None, "error": f"Error al listar detalles del pedido: {e}"}
    except Exception as e:
        import traceback
        traceback.print_exc()  # ← agrega esta línea
        return {"data": None, "error": f"Error al listar detalles del pedido: {e}"}


# ======================================================
# FUNCIONES EXISTENTES (SIN CAMBIOS)
# ======================================================

async def list_detalle_pedidos(jwt: str = None, skip: int = 0, limit: int = 100):
    try:
        res = _table().select("*", count=CountMethod.exact).range(skip, skip + limit - 1).execute()
        return {"data": {"items": res.data or [], "total": res.count or 0}, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al mostrar los registros {e}"}


async def get_detalle_pedido(detalle_pedido_id: int, jwt: str = None):
    try:
        res = _table().select("*").eq("id", str(detalle_pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Detalle pedido no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al obtener el detalle pedido {e}"}


async def create_detalle_pedido(datos: dict, jwt: str = None):
    try:
        if not datos:
            return {"data": None, "error": "Error al crear el detalle pedido: datos vacíos"}
        datos = jsonable_encoder(datos)
        res = _table().insert(datos).execute()
        return {"data": res.data[0] if res.data else None, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al crear el detalle pedido {e}"}


async def update_detalle_pedido(detalle_pedido_id: int, datos: dict, jwt: str = None):
    try:
        if not datos:
            return {"data": None, "error": "Error al actualizar el detalle pedido: datos vacíos"}
        datos = jsonable_encoder(datos)
        res = _table().update(datos).eq("id", str(detalle_pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Detalle pedido no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al actualizar el detalle pedido {e}"}


async def delete_detalle_pedido(detalle_pedido_id: int, jwt: str = None):
    try:
        res = _table().delete().eq("id", str(detalle_pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Detalle pedido no encontrado o no se pudo eliminar"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al eliminar el detalle pedido {e}"}