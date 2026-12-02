from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://axion_app@localhost:5432/axion"
    oidc_issuer: str = "http://localhost:8080/realms/axion"
    oidc_internal_url: str = "http://localhost:8080/realms/axion"
    oidc_audience: str = "axion-api"
    model_config = SettingsConfigDict(env_file=None, extra="ignore")


@lru_cache
def settings():
    return Settings()
