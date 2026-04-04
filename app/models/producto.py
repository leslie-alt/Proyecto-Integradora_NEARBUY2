# vamos a definir el esquema de datos para los Productoos y validaciones 

from pydantic import BaseModel, Field, field_validator
from datetime import datetime, date
from uuid import UUID
from typing import Optional


def validar_fecha_creacion(value: datetime | None) -> datetime | None:
    if value is not None:
        now = datetime.now()
        if value.tzinfo is not None:
            value = value.replace(tzinfo=None)
        if value.date() < now.date():
            # Permitimos fechas pasadas pero no futuras si fuera el caso, 
            # o simplemente normalizamos. En este caso ajustamos a la lógica de perfil.
            pass
    return value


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
    

    @field_validator("fecha_creacion")
    @classmethod
    def validar_fecha_creacion_model(cls, value: datetime | None) -> datetime | None:
        return validar_fecha_creacion(value)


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
    
    @field_validator("fecha_creacion")
    @classmethod
    def validar_fecha_creacion_model(cls, value: datetime | None) -> datetime | None:
        return validar_fecha_creacion(value)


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