import os
from typing import List, Union, Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DATABASE: str = "network_security"
    MONGODB_COLLECTION: str = "network_logs"
    MONGODB_DIAGNOSIS_COLLECTION: str = "diagnosis_results"

    # CORS_ORIGINS can be a comma-separated list of URLs
    CORS_ORIGINS: Union[str, List[str]] = "http://localhost:5173"

    DEFAULT_INTERFACE: str = ""
    FLOW_TIMEOUT_SECONDS: int = 30

    # Phase 6: Agentic AI configuration
    LLM_PROVIDER: str = "gemini"  # gemini | openai | ollama | mock
    LLM_MODEL: str = "gemini-1.5-pro"
    LLM_BASE_URL: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None

    MAX_DIAGNOSIS_STEPS: int = 6
    MAX_TOOL_CALLS: int = 10
    MAX_DIAGNOSIS_DURATION_SECONDS: int = 60

    PING_TIMEOUT_SECONDS: int = 5
    TRACEROUTE_TIMEOUT_SECONDS: int = 15
    DNS_TIMEOUT_SECONDS: int = 5
    PORT_TIMEOUT_SECONDS: int = 5

    RECENT_FLOW_CONTEXT_LIMIT: int = 20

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
