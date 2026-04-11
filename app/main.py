from fastapi import FastAPI
from app.core.exceptions import validation_exception_handler
from app.routes import auth_routes, categoria_routes, producto_routes, pedido_routes, perfil_routes, detalle_pedido, reportes_routes
from fastapi.exceptions import RequestValidationError
from starlette.types import ExceptionHandler
from typing import cast
from app.core.config import config
from fastapi.middleware.cors import CORSMiddleware
from app.routes import ia_routes



app = FastAPI()

# registrar archivo de rutas
@app.get("/", tags=["health"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "message": "API inventario activa"}

app.add_middleware(
    CORSMiddleware,
    #allow_origins = config.allowed_origins
    allow_origins=["*"], # Permitimos temporalmente todos los orígenes para solucionar el error de CORS
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar archivo de rutas
app.include_router(auth_routes.router) # Agregamos la ruta de autenticación
app.include_router(producto_routes.router)
app.include_router(categoria_routes.router)
app.include_router(pedido_routes.router)
app.include_router(perfil_routes.router)
app.include_router(detalle_pedido.router)
app.include_router(reportes_routes.router)
app.include_router(ia_routes.router)

            # registrar el manejador de excepciones personalizado
app.add_exception_handler(
    RequestValidationError,
    cast(ExceptionHandler, validation_exception_handler),
)


