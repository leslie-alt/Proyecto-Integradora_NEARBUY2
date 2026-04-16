# vamos a definir el esquema de datos para los Productoos y validaciones 

from pydantic import BaseModel, Field
from datetime import datetime




class ProductoCreate(BaseModel):
    id_categoria: int
    nombre: str = Field(min_length=3, max_length=200)
    descripcion: str | None = Field(default=None, max_length=300)
    precio: float = Field(gt=0)
    stock: int = Field(ge=0)
    imagen_url: str | None = Field(default=None, max_length=200)
    tags: str | None = Field(default=None, max_length=300)
    codigo: str | None = Field(default=None, max_length=50)
    fecha_creacion: datetime | None = Field(default_factory=datetime.now)
    


class ProductoUpdate(BaseModel):
    id_categoria: int | None = Field(default=None)
    nombre: str | None = Field(default=None, min_length=3, max_length=200)
    descripcion: str | None = Field(default=None, max_length=300)
    precio: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    imagen_url: str | None = Field(default=None, max_length=200)
    tags: str | None = Field(default=None, max_length=300)
    codigo: str | None = Field(default=None, max_length=50)
    fecha_creacion: datetime | None = Field(default=None)
    
    


class ProductoOut(BaseModel):
    id: int
    id_categoria: int
    nombre: str
    descripcion: str | None = Field(default=None)
    precio: float
    stock: int
    imagen_url: str | None = Field(default=None)
    tags: str | None = Field(default=None)
    codigo: str | None = Field(default=None)
    fecha_creacion: datetime | None = Field(default=None)
    
    
    class Config:
        from_attributes = True


class ProductoList(BaseModel):
    total: int
    items: list[ProductoOut]


class OneProducto(BaseModel):
    items: list[ProductoOut]