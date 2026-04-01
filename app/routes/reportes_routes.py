from fastapi import APIRouter, Query
from datetime import date
from app.services.reportes_service import (
    get_ventas_diarias,
    get_ventas_semanales,
    get_ventas_mensuales,
    get_productos_mas_vendidos,
)

router = APIRouter(prefix="/reportes", tags=["reportes"])


@router.get("/ventas-diarias", name="ventas_diarias")
def api_ventas_diarias(
    fecha: date | None = Query(None, description="Fecha específica para el reporte")
):
    return get_ventas_diarias(fecha)


@router.get("/ventas-semanales", name="ventas_semanales")
def api_ventas_semanales(
    fecha_inicio: date | None = Query(None, description="Fecha de inicio de la semana"),
    fecha_fin: date | None = Query(None, description="Fecha de fin de la semana"),
):
    return get_ventas_semanales(fecha_inicio, fecha_fin)


@router.get("/ventas-mensuales", name="ventas_mensuales")
def api_ventas_mensuales(
    mes: int | None = Query(None, ge=1, le=12, description="Mes del año"),
    anio: int | None = Query(None, ge=2000, description="Año"),
):
    return get_ventas_mensuales(mes, anio)


@router.get("/productos-mas-vendidos", name="productos_mas_vendidos")
def api_productos_mas_vendidos(
    limit: int = Query(10, ge=1, description="Número de productos a mostrar")
):
    return get_productos_mas_vendidos(limit)