"""
ia.py — Schemas Pydantic para el módulo de Inteligencia Artificial.
Endpoints: recomendación, tendencias, baja rotación.
"""

from pydantic import BaseModel, Field
from typing import Optional


class ProductoRecomendado(BaseModel):
    id: int
    nombre: str | None = None
    descripcion: str | None = None
    precio: float | None = None
    imagen_url: str | None = None
    tags: str | None = None
    razon: str = Field(description="Por qué se recomienda este producto")


class RecomendacionResponse(BaseModel):
    busqueda: str
    producto_encontrado: str | None = None
    recomendacion: ProductoRecomendado | None = None
    metodo: str = Field(description="personal | global | tags | ninguno")


class ProductoTendencia(BaseModel):
    id: int
    nombre: str | None = None
    descripcion: str | None = None
    precio: float | None = None
    imagen_url: str | None = None
    cantidad_vendida: int
    posicion: int


class TendenciasResponse(BaseModel):
    total: int
    productos: list[ProductoTendencia]


class ProductoBajaRotacion(BaseModel):
    id: int
    nombre: str | None = None
    descripcion: str | None = None
    precio: float | None = None
    stock: int | None = None
    imagen_url: str | None = None
    veces_vendido: int


class BajaRotacionResponse(BaseModel):
    total: int
    productos: list[ProductoBajaRotacion]