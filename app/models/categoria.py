from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from uuid import UUID

def validar_fecha_creacion(value: datetime | None) -> datetime | None:
    if value is not None:
        # Aseguramos que ambas fechas sean 'naive' (sin zona horaria) para poder compararlas
        now = datetime.now()
        if value.tzinfo is not None:
            value = value.replace(tzinfo=None)
        if value > now:
            raise ValueError("La fecha de creación no puede ser mayor a la fecha actual.")
    return value

class categoriaCreate(BaseModel):
    nombre: str = Field(min_length=3, max_length=100)
    descripcion: str | None = Field(default=None, max_length=300)
    fecha_creacion: datetime | None = Field(default_factory=datetime.now)

    @field_validator("fecha_creacion")
    @classmethod
    def validar_fecha_creacion_model(cls, value: datetime | None) -> datetime | None:
        return validar_fecha_creacion(value)

class categoriaUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=3, max_length=100)
    descripcion: str | None = Field(default=None, max_length=300)
    fecha_creacion: datetime | None = Field(default=None)

    @field_validator("fecha_creacion")
    @classmethod
    def validar_fecha_creacion_model(cls, value: datetime | None) -> datetime | None:
        return validar_fecha_creacion(value)
    
    
class categoriaOut(BaseModel):
    id: int
    nombre: str | None= Field(default=None, min_length=3, max_length=200) 
    descripcion: str | None= Field(default=None, min_length=3, max_length=200) 
    fecha_creacion: datetime | None = Field(default=None)


    class Config:
        from_attributes = True


class categoriaList(BaseModel):
    total: int
    items: list[categoriaOut]

class OnecategoriaOut(BaseModel):
    items: list[categoriaOut]