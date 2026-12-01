from functools import lru_cache

from cryptography.fernet import Fernet
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/academico"
    admin_user: str = "admin"
    admin_password: str = ""
    session_hours: int = 8
    codigo_longitud: int = 4
    codigo_clave: str = ""
    cors_origins: str = ""
    cors_origin_regex: str = ""

    @field_validator("database_url")
    @classmethod
    def normalizar_database_url(cls, valor: str) -> str:
        url = valor.strip()
        if url.startswith("postgres://"):
            return "postgresql+asyncpg://" + url[len("postgres://") :]
        if url.startswith("postgresql://"):
            return "postgresql+asyncpg://" + url[len("postgresql://") :]
        return url

    def origenes_cors(self) -> list[str]:
        return [
            origen.strip().rstrip("/")
            for origen in self.cors_origins.split(",")
            if origen.strip()
        ]

    @field_validator("codigo_clave")
    @classmethod
    def validar_clave(cls, valor: str) -> str:
        if valor:
            try:
                Fernet(valor.encode("utf-8"))
            except Exception as error:
                raise ValueError("CODIGO_CLAVE debe ser una clave Fernet válida") from error
        return valor

    @field_validator("codigo_longitud")
    @classmethod
    def validar_longitud(cls, valor: int) -> int:
        if valor not in (4, 6):
            raise ValueError("La longitud del código debe ser 4 o 6")
        return valor


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
