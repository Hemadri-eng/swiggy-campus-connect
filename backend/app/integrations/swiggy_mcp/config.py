"""Configuration for Swiggy Food MCP (official Swiggy Builders Club)."""
from dataclasses import dataclass
from app.core.config import settings


@dataclass(frozen=True)
class SwiggyMCPConfig:
    base_url: str = settings.SWIGGY_MCP_BASE_URL.rstrip("/")
    food_endpoint: str = settings.SWIGGY_MCP_FOOD_URL.rstrip("/")
    redirect_uri: str = settings.effective_mcp_redirect_uri
    client_name: str = settings.SWIGGY_MCP_CLIENT_NAME
    timeout_seconds: int = settings.SWIGGY_MCP_TIMEOUT_SECONDS
    max_retries: int = settings.SWIGGY_MCP_MAX_RETRIES

    @property
    def auth_server_metadata_url(self) -> str:
        return f"{self.base_url}/.well-known/oauth-authorization-server"

    @property
    def protected_resource_metadata_url(self) -> str:
        return f"{self.base_url}/.well-known/oauth-protected-resource"


mcp_config = SwiggyMCPConfig()
