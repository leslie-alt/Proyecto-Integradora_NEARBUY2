


from fastapi.encoders import jsonable_encoder
from postgrest import CountMethod
from app.core.supabase_client import get_supabase_admin_client


def _table():
    sb = get_supabase_admin_client()
    return sb.table("detalle_pedido")

async def list_detalles_por_pedido(id_pedido: int):
    try:
        admin = get_supabase_admin_client()
        
        # Una sola query con JOIN
        res = (
            admin.table("detalle_pedido")
            .select("id, cantidad, precio_unitario, productos(id, nombre, descripcion)", count=CountMethod.exact)
            .eq("id_pedido", str(id_pedido))
            .execute()
        )
        
        items = []
        for d in (res.data or []):
            producto = d.pop("productos", {}) or {}
            d["nombre_producto"] = producto.get("nombre") or producto.get("descripcion") or f"Producto #{d.get('id_producto', '?')}"
            items.append(d)
        
        return {"data": {"items": items, "total": res.count or 0}, "error": None}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"data": None, "error": f"Error al listar detalles del pedido: {e}"}



async def list_detalle_pedidos( skip: int = 0, limit: int = 100):
    try:
        res = _table().select("*", count=CountMethod.exact).range(skip, skip + limit - 1).execute()
        return {"data": {"items": res.data or [], "total": res.count or 0}, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al mostrar los registros {e}"}


async def get_detalle_pedido(detalle_pedido_id: int):
    try:
        res = _table().select("*").eq("id", str(detalle_pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Detalle pedido no encontrado"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al obtener el detalle pedido {e}"}


async def create_detalle_pedido(datos: dict):
    try:
        if not datos:
            return {"data": None, "error": "Error al crear el detalle pedido: datos vacíos"}
        datos = jsonable_encoder(datos)
        res = _table().insert(datos).execute()
        return {"data": res.data[0] if res.data else None, "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al crear el detalle pedido {e}"}


async def update_detalle_pedido(detalle_pedido_id: int, datos: dict):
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


async def delete_detalle_pedido(detalle_pedido_id: int):
    try:
        res = _table().delete().eq("id", str(detalle_pedido_id)).execute()
        if not res.data:
            return {"data": None, "error": "Detalle pedido no encontrado o no se pudo eliminar"}
        return {"data": res.data[0], "error": None}
    except Exception as e:
        return {"data": None, "error": f"Error al eliminar el detalle pedido {e}"}