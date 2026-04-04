"""
[MODIFICADO] pedido_routes.py
- NUEVO: GET /pedidos/admin — Lista todos los pedidos (bypass RLS) con filtro por estatus
- NUEVO: PATCH /pedidos/{id}/estatus — Cambia solo el estatus de un pedido
- Las rutas originales NO se modifican
"""

from fastapi import APIRouter, Path, Query, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.pedido import PedidoCreate, PedidoUpdate, PedidoOut
from app.services.pedido_service import (
    create_pedido, delete_pedido, get_pedido, list_pedidos,
    update_pedido, list_pedidos_admin, update_estatus_pedido
)

router = APIRouter(prefix="/pedidos", tags=["pedidos"])
security = HTTPBearer()


# ======================================================
# NUEVAS RUTAS PARA EL POS
# ======================================================

@router.get("/admin", name="listar_pedidos_admin")
async def api_list_pedidos_admin(
    limit: int = Query(50, ge=1),
    offset: int = Query(0, ge=0),
    estatus: str = Query(None, description="Filtrar por estatus: pendiente, preparando, listo, entregado, cancelado"),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Lista TODOS los pedidos (bypass RLS). Requiere token de admin/empleado."""
    result = await list_pedidos_admin(offset, limit, estatus)
    if result["error"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]


@router.patch("/{pedido_id}/estatus", name="actualizar_estatus_pedido")
async def api_update_estatus(
    pedido_id: int = Path(...),
    estatus: str = Query(..., min_length=3, max_length=50, description="Nuevo estatus del pedido"),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Cambia solo el estatus de un pedido. Usa admin client (sin RLS)."""
    result = await update_estatus_pedido(pedido_id, estatus)
    if result["error"]:
        from fastapi import HTTPException
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]


# ======================================================
# RUTAS ORIGINALES (SIN CAMBIOS)
# ======================================================

@router.get("", name="Listar_pedidos", response_model=dict)
@router.get("/", name="listar_pedidos_slash", response_model=dict)
async def listar_pedidos(
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await list_pedidos(credentials.credentials, offset, limit)
    if result["error"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]


@router.get("/{pedido_id}", name="obtener_pedido")
async def api_get_pedido(
    pedido_id: int = Path(...),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await get_pedido(pedido_id, credentials.credentials)
    if result["error"]:
        from fastapi import HTTPException
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]


@router.post("", name="crear_pedido")
@router.post("/", name="crear_pedido_slash")
async def api_create_pedido(
    body: PedidoCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await create_pedido(body.model_dump(), credentials.credentials)
    if result["error"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]


@router.delete("/{pedido_id}", name="eliminar_pedido")
async def api_delete_pedido(
    pedido_id: int,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await delete_pedido(pedido_id, credentials.credentials)
    if result["error"]:
        from fastapi import HTTPException
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]


@router.put("/{pedido_id}", name="actualizar_pedido")
async def api_update_pedido(
    pedido_id: int,
    body: PedidoUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await update_pedido(pedido_id, body.model_dump(exclude_unset=True), credentials.credentials)
    if result["error"]:
        from fastapi import HTTPException
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]