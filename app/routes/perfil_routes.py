from uuid import UUID
from fastapi import APIRouter, Path, Query, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.perfil import PerfilListResponse, perfilCreate, perfilOut, perfilUpdate
from app.services.perfil_service import create_perfil, delete_perfil, get_perfil, list_perfil, update_perfil

router = APIRouter(tags=["perfil"])
security = HTTPBearer()

@router.get("/perfil", response_model=PerfilListResponse, name="listar_perfil")
@router.get("/perfil/", response_model=PerfilListResponse, name="listar_perfiles_slash")
def listar_perfiles(limit: int = Query(10, ge=1), offset: int = Query(0, ge=0)):
    return list_perfil(skip=offset, limit=limit)

@router.get("/perfil/{perfil_id}", response_model=perfilOut, name="obtener_perfil")
def api_get_perfil(perfil_id: UUID = Path(...)):
    return get_perfil(perfil_id)

@router.post("/perfil", response_model=perfilOut, name="crear_perfil")
@router.post("/perfil/", response_model=perfilOut, name="crear_perfil_slash")
def api_create_perfil(body: perfilCreate):
    return create_perfil(body.model_dump(by_alias=False))

@router.delete("/perfil/{perfil_id}", name="eliminar_perfil")
def api_delete_perfil(perfil_id: UUID):
    return delete_perfil(perfil_id)

@router.put("/perfil/{perfil_id}", response_model=perfilOut, name="actualizar_perfil")
def api_update_perfil(perfil_id: UUID, body: perfilUpdate, credentials: HTTPAuthorizationCredentials = Depends(security)):
    return update_perfil(perfil_id, body.model_dump(exclude_unset=True, by_alias=False), credentials.credentials)


@router.patch("/perfil/{perfil_id}", response_model=perfilOut, name="actualizar_perfil_parcial")
def api_patch_perfil(perfil_id: UUID, body: perfilUpdate, credentials: HTTPAuthorizationCredentials = Depends(security)):
    return update_perfil(perfil_id, body.model_dump(exclude_unset=True, by_alias=False), credentials.credentials)