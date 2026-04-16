from pydantic import BaseModel, Field
from datetime import datetime



class categoriaCreate(BaseModel):
    nombre: str = Field(min_length=3, max_length=100)
    descripcion: str | None = Field(default=None, max_length=300)
    fecha_creacion: datetime | None = Field(default_factory=datetime.now)
    
   

class categoriaUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=3, max_length=100)
    descripcion: str | None = Field(default=None, max_length=300)
    fecha_creacion: datetime | None = Field(default=None)

    
    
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