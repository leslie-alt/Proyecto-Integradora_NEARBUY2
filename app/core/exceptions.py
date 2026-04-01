from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder # <--- Importamos esto

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        # Usamos jsonable_encoder para limpiar los errores antes de enviarlos
        content=jsonable_encoder({"detail": exc.errors()})
    )