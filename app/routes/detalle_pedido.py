"""
[MODIFICADO] detalle_pedido_routes.py
- NUEVO: GET /detalle_pedido/pedido/{pedido_id} — Lista detalles de un pedido específico
- Las rutas originales NO se modifican
"""

from fastapi import APIRouter, Path, Query, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.services.detalle_pedido_service import (
    list_detalle_pedidos, get_detalle_pedido, create_detalle_pedido,
    update_detalle_pedido, delete_detalle_pedido, list_detalles_por_pedido
)
from app.models.detalle_pedido import detalle_pedidoCreate, detalle_pedidoOut, detalle_pedidoUpdate

router = APIRouter(prefix="/detalle_pedido", tags=["detalle_pedido"])
security = HTTPBearer()


# ======================================================
# NUEVO: Detalles por pedido
# IMPORTANTE: Va ANTES de /{detalle_pedido_id} para evitar conflicto
# ======================================================

@router.get("/pedido/{pedido_id}", name="listar_detalles_por_pedido")
async def api_list_detalles_por_pedido(
    pedido_id: int = Path(..., description="ID del pedido"),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Lista todos los detalles (productos) de un pedido específico."""
    result = await list_detalles_por_pedido(pedido_id)
    if result["error"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]


# ======================================================
# RUTAS ORIGINALES (SIN CAMBIOS)
# ======================================================

@router.get("", name="listar_detallePedidos")
@router.get("/", name="listar_detallePedidos_slash")
async def listar_detalle_pedidos(
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await list_detalle_pedidos(credentials.credentials, offset, limit)
    if result["error"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]


@router.get("/{detalle_pedido_id}", name="obtener_detalle_pedido")
async def api_obtener_detalle_pedido(
    detalle_pedido_id: int = Path(...),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await get_detalle_pedido(detalle_pedido_id, credentials.credentials)
    if result["error"]:
        from fastapi import HTTPException
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]


@router.post("", name="crear_detalle_pedido")
@router.post("/", name="crear_detalle_pedido_slash")
async def api_crear_detalle_pedido(
    body: detalle_pedidoCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await create_detalle_pedido(body.model_dump(), credentials.credentials)
    if result["error"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]


@router.put("/{detalle_pedido_id}", name="actualizar_detalle_pedido")
async def api_actualizar_detalle_pedido(
    detalle_pedido_id: int = Path(...),
    body: detalle_pedidoUpdate = ...,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await update_detalle_pedido(detalle_pedido_id, body.model_dump(exclude_unset=True), credentials.credentials)
    if result["error"]:
        from fastapi import HTTPException
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]


@router.delete("/{detalle_pedido_id}", name="eliminar_detalle_pedido")
async def api_eliminar_detalle_pedido(
    detalle_pedido_id: int = Path(...),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await delete_detalle_pedido(detalle_pedido_id, credentials.credentials)
    if result["error"]:
        from fastapi import HTTPException
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]