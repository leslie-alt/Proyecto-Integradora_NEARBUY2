
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]


class Config(BaseSettings):
    supabase_url: str = Field(default="", alias="SUPABASE_URL")
    supabase_key: str = Field(default="", alias="SUPABASE_KEY")
    supabase_service_role_key: str = Field(default="", alias="SUPABASE_SERVICE_ROLE_KEY")
    supabase_schema: str = Field(default="public", alias="SUPABASE_SCHEMA")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.supabase_url:
            print("ERROR: SUPABASE_URL no cargada")
        if not self.supabase_key:
            print("ERROR: SUPABASE_KEY no cargada")
        if not self.supabase_service_role_key:
            print("ERROR: SUPABASE_SERVICE_ROLE_KEY no cargada")
    allowed_origins: list[str] = Field(default_factory=lambda: DEFAULT_ALLOWED_ORIGINS.copy(), alias="ALLOWED_ORIGINS")
    jwt_secret_key: str = Field(default="CAMBIAR_A_UN_SECRET_FUERTE", alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=60, alias="JWT_EXPIRE_MINUTES")

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_allowed_origins(cls, value):
        if value is None or value == "":
            return DEFAULT_ALLOWED_ORIGINS.copy()

        if isinstance(value, list):
            cleaned = [origin.strip() for origin in value if origin and origin.strip()]
            return cleaned or DEFAULT_ALLOWED_ORIGINS.copy()

        if isinstance(value, str):
            raw_value = value.strip()
            if not raw_value:
                return DEFAULT_ALLOWED_ORIGINS.copy()

            if raw_value.startswith("[") and raw_value.endswith("]"):
                raw_value = raw_value[1:-1]

            origins = [
                origin.strip().strip('"').strip("'")
                for origin in raw_value.split(",")
                if origin.strip()
            ]
            return origins or DEFAULT_ALLOWED_ORIGINS.copy()

        raise ValueError("ALLOWED_ORIGINS debe ser una lista o un string separado por comas")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


config = Config()