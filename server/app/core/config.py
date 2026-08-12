import os
from typing import List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DATABASE: str = "network_security"
    MONGODB_COLLECTION: str = "network_logs"

    # CORS_ORIGINS can be a comma-separated list of URLs
    CORS_ORIGINS: Union[str, List[str]] = "http://localhost:5173"

    DEFAULT_INTERFACE: str = ""
    FLOW_TIMEOUT_SECONDS: int = 30

    @field_validator("CORS_ORIGINS")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            return [x.strip() for x in v.split(",") if x.strip()]
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
