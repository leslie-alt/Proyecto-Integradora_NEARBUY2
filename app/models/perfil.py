from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


def validar_fecha_registro(value: datetime | None) -> datetime | None:
    if value is not None:
        # Aseguramos que ambas fechas sean 'naive' (sin zona horaria) para poder compararlas
        now = datetime.now()
        if value.tzinfo is not None:
            value = value.replace(tzinfo=None)
        if value > now:
            raise ValueError("La fecha de registro no puede ser mayor a la fecha actual.")
    return value


class PerfilBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    nombre_usuario: str = Field(min_length=3, max_length=50)
    email: str | None = Field(default=None, max_length=100) # Opcional para el cliente
    telefono: str = Field(min_length=10, max_length=15)
    rol: str = Field(min_length=3, max_length=50)

class perfilCreate(PerfilBase):
    # El ID es opcional porque lo generará Auth o el Trigger
    id: UUID | None = Field(default=None) 
    fecha_registro: datetime | None = Field(default_factory=datetime.now)
    contrasena: str = Field(
        min_length=6, 
        validation_alias="contraseña", 
        serialization_alias="contrasena"
    )

    @field_validator("fecha_registro")
    @classmethod
    def validar_fecha_registro_model(cls, value: datetime | None) -> datetime | None:
        return validar_fecha_registro(value)


class perfilUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID | None = None
    nombre_usuario: str | None = Field(default=None, min_length=3, max_length=50)
    email: str | None = Field(default=None, min_length=5, max_length=100) # Nuevo campo email
    telefono: str | None = Field(default=None, min_length=10, max_length=15)
    fecha_registro: datetime | None = Field(default=None)
    rol: str | None = Field(default=None, min_length=3, max_length=50)
    contrasena: str | None = Field(default=None, min_length=6, validation_alias="contraseña", serialization_alias="contrasena")

    @field_validator("fecha_registro")
    @classmethod
    def validar_fecha_registro_model(cls, value: datetime | None) -> datetime | None:
        return validar_fecha_registro(value)


class perfilOut(PerfilBase):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    fecha_registro: datetime
    contrasena: str = Field(serialization_alias="contrasena")


class PerfilListResponse(BaseModel):
    items: list[perfilOut]
    total: int


class LoginIn(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    nombre_usuario: str = Field(min_length=3, max_length=50)
    contrasena: str = Field(min_length=6, validation_alias="contraseña", serialization_alias="contrasena")


class RegisterIn(perfilCreate):
    pass


class ForgotPasswordIn(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    nombre_usuario: str = Field(min_length=3, max_length=50)


class ResetPasswordIn(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    token: str = Field(min_length=1)
    nueva_contrasena: str = Field(
        min_length=6,
        validation_alias="new_password",
        serialization_alias="nueva_contrasena",
    )
