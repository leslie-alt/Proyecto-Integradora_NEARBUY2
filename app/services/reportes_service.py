"""
[MODIFICADO] reportes_service.py
- FIX: Todas las consultas de ventas ahora filtran por estatus 'entregado' o 'completado'
       para que solo cuenten como venta los pedidos que realmente se concretaron.
- Pedidos pendientes, preparando o cancelados NO se cuentan como ventas.
"""

from datetime import date, datetime, timedelta
from fastapi import HTTPException
from app.core.supabase_client import get_supabase_admin_client


def _table_pedidos():
    sb = get_supabase_admin_client()
    return sb.table("pedidos")


def _table_detalle_pedidos():
    sb = get_supabase_admin_client()
    return sb.table("detalle_pedido")


# Estatus que cuentan como venta real
ESTATUS_VENTA = ['entregado', 'completado']


async def get_ventas_diarias(fecha: date | None):
    try:
        if fecha is None:
            fecha = date.today()

        inicio = datetime.combine(fecha, datetime.min.time())
        fin = inicio + timedelta(days=1)

        query = _table_pedidos().select("id,total,fecha_creacion,estatus") \
            .gte("fecha_creacion", inicio.isoformat()) \
            .lt("fecha_creacion", fin.isoformat())

        # Filtrar solo ventas reales (entregado o completado)
        query = query.in_("estatus", ESTATUS_VENTA)

        res = query.execute()
        items = res.data or []
        total = sum(item.get("total", 0) for item in items)
        return {"fecha": fecha.isoformat(), "total": total, "ventas": items}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en ventas diarias: {e}")


async def get_ventas_semanales(fecha_inicio: date | None, fecha_fin: date | None):
    try:
        if fecha_inicio is None and fecha_fin is None:
            hoy = date.today()
            fecha_fin = hoy
            fecha_inicio = hoy - timedelta(days=7)
        elif fecha_inicio is None or fecha_fin is None:
            raise HTTPException(status_code=400, detail="fecha_inicio y fecha_fin deben proporcionarse juntos")

        inicio = datetime.combine(fecha_inicio, datetime.min.time())
        fin = datetime.combine(fecha_fin + timedelta(days=1), datetime.min.time())

        query = _table_pedidos().select("id,total,fecha_creacion,estatus") \
            .gte("fecha_creacion", inicio.isoformat()) \
            .lt("fecha_creacion", fin.isoformat())

        # Filtrar solo ventas reales
        query = query.in_("estatus", ESTATUS_VENTA)

        res = query.execute()
        items = res.data or []
        total = sum(item.get("total", 0) for item in items)

        return {"fecha_inicio": fecha_inicio.isoformat(), "fecha_fin": fecha_fin.isoformat(), "total": total, "ventas": items}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en ventas semanales: {e}")


async def get_ventas_mensuales(mes: int | None, anio: int | None):
    try:
        hoy = date.today()
        if mes is None:
            mes = hoy.month
        if anio is None:
            anio = hoy.year

        inicio = datetime(anio, mes, 1)
        if mes == 12:
            fin = datetime(anio + 1, 1, 1)
        else:
            fin = datetime(anio, mes + 1, 1)

        query = _table_pedidos().select("id,total,fecha_creacion,estatus") \
            .gte("fecha_creacion", inicio.isoformat()) \
            .lt("fecha_creacion", fin.isoformat())

        # Filtrar solo ventas reales
        query = query.in_("estatus", ESTATUS_VENTA)

        res = query.execute()
        items = res.data or []
        total = sum(item.get("total", 0) for item in items)

        return {"mes": mes, "anio": anio, "total": total, "ventas": items}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en ventas mensuales: {e}")


async def get_productos_mas_vendidos(limit: int = 10):
    try:
        # JOIN detalle_pedido → pedidos, filtrar solo ventas reales
        detalle = _table_detalle_pedidos() \
            .select("id_producto, cantidad, pedidos!inner(estatus)") \
            .in_("pedidos.estatus", ESTATUS_VENTA) \
            .execute()

        if not detalle.data:
            return {"limit": limit, "productos": []}

        agregados = {}
        for item in detalle.data:
            # Solo contar si el pedido asociado tiene estatus válido
            pedido = item.get("pedidos") or {}
            if pedido.get("estatus") not in ESTATUS_VENTA:
                continue
            producto_id = item.get("id_producto")
            cantidad = item.get("cantidad", 0) or 0
            agregados[producto_id] = agregados.get(producto_id, 0) + cantidad

        top = sorted(agregados.items(), key=lambda x: x[1], reverse=True)[:limit]
        productos = [
            {"id_producto": pid, "cantidad_vendida": cantidad}
            for pid, cantidad in top
        ]
        return {"limit": limit, "productos": productos}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en productos mas vendidos: {e}")