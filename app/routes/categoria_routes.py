from fastapi import APIRouter, Path, Query, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.categoria import categoriaCreate, categoriaOut, categoriaUpdate, categoriaList, OnecategoriaOut
from app.services.categoria_service import create_categoria, get_categoria, list_categoria, delete_categoria, update_categoria

router = APIRouter(prefix="/categorias", tags=["categorias"])
security = HTTPBearer()

@router.get("", name="listar categorias")
@router.get("/", name="listar_categorias_slash")
async def listar_categorias(limit: int = Query(10, ge=1), offset: int = Query(0, ge=0)):
    result = await list_categoria(offset, limit)
    if result["error"]:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=result["error"])
    return result["data"]

@router.get("/{categoria_id}", name="obtener categoria")
async def obtener_categoria(categoria_id: int = Path(...)):
    result = await get_categoria(categoria_id)
    if result["error"]:
        from fastapi import HTTPException
        status = 404 if "no encontrada" in result["error"] else 500
        raise HTTPException(status_code=status, detail=result["error"])
    return result["data"]

@router.post("", name="crear categoria")
@router.post("/", name="crear_categoria_slash")
async def crear_categoria(body: categoriaCreate, credentials: HTTPAuthorizationCredentials = Depends(security)):
    return await create_categoria(body.model_dump(), credentials.credentials)

@router.delete("/{categoria_id}", name="eliminar categoria")
async def eliminar_categoria(categoria_id: int = Path(...), credentials: HTTPAuthorizationCredentials = Depends(security)):
    return await delete_categoria(categoria_id, credentials.credentials)

@router.put("/{categoria_id}", name="actualizar categoria")
async def actualizar_categoria(categoria_id: int = Path(...), body: categoriaUpdate = None, credentials: HTTPAuthorizationCredentials = Depends(security)):
    return await update_categoria(categoria_id, body.model_dump(exclude_unset=True), credentials.credentials)