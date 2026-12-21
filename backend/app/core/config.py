"""Core configuration loaded from environment variables."""
from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
UPLOADS_DIR = BACKEND_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "Swiggy Campus Connect"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = f"sqlite:///{(BACKEND_DIR / 'swiggy_campus_connect.db').as_posix()}"

    SECRET_KEY: str = "dev-only-secret-change-in-production-swiggy-campus-connect-2026"
    JWT_SECRET: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    FRONTEND_URL: str = "http://localhost:5173"
    BACKEND_URL: str = "http://localhost:8000"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Optional server-side LLM configuration for BiteMate
    LLM_PROVIDER: str = "auto"  # auto | openai | gemini | local
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"

    # Swiggy Food MCP Configuration
    SWIGGY_MCP_BASE_URL: str = "https://mcp.swiggy.com"
    SWIGGY_MCP_FOOD_URL: str = "https://mcp.swiggy.com/food"
    SWIGGY_MCP_REDIRECT_URI: str = ""
    SWIGGY_MCP_CLIENT_NAME: str = "Swiggy Campus Connect Prototype"
    SWIGGY_MCP_DEFAULT_MODE: str = "demo"
    SWIGGY_MCP_TIMEOUT_SECONDS: int = 15
    SWIGGY_MCP_MAX_RETRIES: int = 2

    @property
    def effective_secret_key(self) -> str:
        return self.JWT_SECRET or self.SECRET_KEY

    @property
    def effective_mcp_redirect_uri(self) -> str:
        if self.SWIGGY_MCP_REDIRECT_URI.strip():
            return self.SWIGGY_MCP_REDIRECT_URI.strip()
        return f"{self.BACKEND_URL.rstrip('/')}/api/mcp/auth/callback"

    @property
    def cors_origin_list(self) -> list[str]:
        origins: list[str] = []
        raw_items = [o.strip().rstrip("/") for o in self.CORS_ORIGINS.split(",") if o.strip()]
        if self.FRONTEND_URL.strip():
            raw_items.append(self.FRONTEND_URL.strip().rstrip("/"))
        for origin in raw_items:
            if origin not in origins:
                origins.append(origin)
        return origins


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
