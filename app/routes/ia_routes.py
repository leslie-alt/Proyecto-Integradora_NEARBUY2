"""
ia_routes.py — Endpoints del módulo de Inteligencia Artificial.

Endpoints:
  GET /ia/recomendacion   → Producto recomendado basado en búsqueda + historial
  GET /ia/tendencias      → Top N productos más vendidos (predicción de demanda)
  GET /ia/baja-rotacion   → Productos con pocas o nulas ventas
  POST /ia/recargar       → Fuerza recarga de datos en memoria (admin)
"""

from fastapi import APIRouter, Query
from app.services.ia_service import (
    get_recomendacion,
    get_tendencias,
    get_baja_rotacion,
    recargar_datos,
)

router = APIRouter(prefix="/ia", tags=["inteligencia-artificial"])


@router.get("/recomendacion", name="ia_recomendacion")
async def api_recomendacion(
    user_id: str = Query(..., description="UUID del usuario"),
    busqueda: str = Query(..., min_length=1, description="Texto de búsqueda o ID del producto"),
):
    """
    Devuelve un producto recomendado basado en:
    1. Historial personal del usuario (si tiene ≥3 pedidos)
    2. Tendencias globales de co-compra
    3. Similitud por tags (fallback)
    """
    return await get_recomendacion(user_id, busqueda)


@router.get("/tendencias", name="ia_tendencias")
async def api_tendencias(
    limit: int = Query(10, ge=1, le=50, description="Número de productos a mostrar"),
):
    """
    Top N productos más vendidos globalmente.
    Útil para: mostrar al cliente qué es popular, y al admin para predecir demanda.
    """
    return await get_tendencias(limit)


@router.get("/baja-rotacion", name="ia_baja_rotacion")
async def api_baja_rotacion(
    limit: int = Query(10, ge=1, le=50, description="Número de productos a mostrar"),
):
    """
    Productos con menor presencia en pedidos (incluye los que nunca se han vendido).
    Útil para: decisiones de inventario — promocionar, descontinuar o reposicionar.
    """
    return await get_baja_rotacion(limit)


@router.post("/recargar", name="ia_recargar")
async def api_recargar():
    """
    Fuerza la recarga de datos del motor de IA.
    Útil después de importaciones masivas o cambios grandes en el catálogo.
    """
    return await recargar_datos()