from fastapi import APIRouter, Path, Query, Depends, Body, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.producto import ProductoCreate, ProductoUpdate, ProductoOut
from app.services.producto_service import (
    list_producto, get_producto, create_producto,
    update_producto, delete_producto, update_stock_producto
)

router = APIRouter(prefix="/productos", tags=["productos"])
security = HTTPBearer()


@router.get("", name="listar_productos")
async def listar_productos(
    limit: int = Query(50, ge=1, le=5000),
    offset: int = Query(0, ge=0),
    categoria_id: int = Query(None)
):
    result = await list_producto(offset, limit, categoria_id)
    if result["error"]:
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]


@router.get("/{product_id}", name="obtener_producto")
async def api_get_product(product_id: int = Path(...)):
    result = await get_producto(product_id)
    if result["error"]:
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]


@router.post("", response_model=ProductoOut, name="crear_producto")
async def api_create_product(
    body: ProductoCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await create_producto(body.model_dump())
    if result["error"]:
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]


@router.delete("/{product_id}", name="eliminar_producto")
async def api_delete_product(
    product_id: int,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await delete_producto(product_id)
    if result["error"]:
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]


@router.put("/{product_id}", response_model=ProductoOut, name="actualizar_producto")
async def api_update_product(
    product_id: int,
    body: ProductoUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await update_producto(product_id, body.model_dump(exclude_unset=True))
    if result["error"]:
        status = 404 if "no encontrado" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]


@router.patch("/{product_id}/stock", name="actualizar_stock_producto")
async def api_update_stock(
    product_id: int,
    cantidad: int = Body(..., embed=True),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    result = await update_stock_producto(product_id, cantidad)
    if result["error"]:
        status = 400 if "insuficiente" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]