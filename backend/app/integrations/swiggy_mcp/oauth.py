"""OAuth 2.1 + PKCE (S256) + Dynamic Client Registration (RFC 7591)
for Swiggy Food MCP.

All credentials, code verifiers, and tokens live strictly on the backend.
Never expose access tokens or client secrets to the frontend.
"""
import base64
import hashlib
import secrets
import time
from dataclasses import dataclass, field
from typing import Any, Optional
from urllib.parse import urlencode

import httpx

from app.integrations.swiggy_mcp.config import mcp_config


@dataclass
class PKCESession:
    state: str
    code_verifier: str
    client_id: str
    redirect_uri: str
    created_at: float = field(default_factory=time.time)


@dataclass
class TokenBundle:
    access_token: str
    token_type: str = "Bearer"
    refresh_token: Optional[str] = None
    expires_at: Optional[float] = None
    scope: Optional[str] = None

    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return time.time() >= (self.expires_at - 30)


class SwiggyMCPOAuthManager:
    """Handles RFC 8414/9728 metadata discovery, RFC 7591 DCR, and OAuth 2.1 PKCE."""

    def __init__(self) -> None:
        self._auth_metadata: Optional[dict[str, Any]] = None
        self._resource_metadata: Optional[dict[str, Any]] = None
        self._metadata_fetched_at: float = 0.0
        self._registered_client: Optional[dict[str, Any]] = None
        self._pending_sessions: dict[str, PKCESession] = {}
        self._active_token: Optional[TokenBundle] = None

    @staticmethod
    def _generate_pkce_pair() -> tuple[str, str]:
        verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode("ascii")
        digest = hashlib.sha256(verifier.encode("ascii")).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
        return verifier, challenge

    async def discover_metadata(self, force: bool = False) -> dict[str, Any]:
        """Fetch live RFC 8414 & RFC 9728 OAuth metadata from mcp.swiggy.com."""
        if not force and self._auth_metadata and (time.time() - self._metadata_fetched_at < 3600):
            return {
                "authorization_server": self._auth_metadata,
                "protected_resource": self._resource_metadata,
                "reachable": True,
                "cached": True,
            }

        async with httpx.AsyncClient(timeout=mcp_config.timeout_seconds) as client:
            auth_resp = await client.get(
                mcp_config.auth_server_metadata_url,
                headers={"User-Agent": "SwiggyCampusConnect/1.0"},
            )
            auth_resp.raise_for_status()
            self._auth_metadata = auth_resp.json()

            res_resp = await client.get(
                mcp_config.protected_resource_metadata_url,
                headers={"User-Agent": "SwiggyCampusConnect/1.0"},
            )
            res_resp.raise_for_status()
            self._resource_metadata = res_resp.json()
            self._metadata_fetched_at = time.time()

        return {
            "authorization_server": self._auth_metadata,
            "protected_resource": self._resource_metadata,
            "reachable": True,
            "cached": False,
        }

    async def register_dynamic_client(self) -> dict[str, Any]:
        """Perform RFC 7591 Dynamic Client Registration if not yet registered."""
        if self._registered_client:
            return self._registered_client

        meta = await self.discover_metadata()
        reg_endpoint = meta["authorization_server"].get("registration_endpoint")
        if not reg_endpoint:
            raise RuntimeError("Swiggy MCP metadata does not advertise a registration_endpoint.")

        payload = {
            "client_name": mcp_config.client_name,
            "redirect_uris": [mcp_config.redirect_uri],
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
            "token_endpoint_auth_method": "none",
            "scope": "mcp:tools mcp:resources",
        }
        async with httpx.AsyncClient(timeout=mcp_config.timeout_seconds) as client:
            resp = await client.post(reg_endpoint, json=payload)
            resp.raise_for_status()
            self._registered_client = resp.json()
            return self._registered_client

    async def build_authorization_url(self) -> dict[str, str]:
        """Start OAuth 2.1 PKCE S256 flow and return browser consent URL."""
        meta = await self.discover_metadata()
        auth_endpoint = meta["authorization_server"]["authorization_endpoint"]
        client_info = await self.register_dynamic_client()
        client_id = client_info["client_id"]

        verifier, challenge = self._generate_pkce_pair()
        state = secrets.token_urlsafe(24)

        self._pending_sessions[state] = PKCESession(
            state=state,
            code_verifier=verifier,
            client_id=client_id,
            redirect_uri=mcp_config.redirect_uri,
        )

        # Clean up expired PKCE sessions (> 15 min)
        cutoff = time.time() - 900
        self._pending_sessions = {k: v for k, v in self._pending_sessions.items() if v.created_at >= cutoff}

        params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": mcp_config.redirect_uri,
            "scope": "mcp:tools mcp:resources",
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "resource": mcp_config.base_url,
        }
        return {
            "authorization_url": f"{auth_endpoint}?{urlencode(params)}",
            "state": state,
            "redirect_uri": mcp_config.redirect_uri,
        }

    async def exchange_code(self, code: str, state: str) -> dict[str, Any]:
        """Exchange authorization code + PKCE verifier for access token."""
        session = self._pending_sessions.pop(state, None)
        if not session:
            raise ValueError("Invalid or expired OAuth state parameter.")

        meta = await self.discover_metadata()
        token_endpoint = meta["authorization_server"]["token_endpoint"]

        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": session.redirect_uri,
            "client_id": session.client_id,
            "code_verifier": session.code_verifier,
        }
        async with httpx.AsyncClient(timeout=mcp_config.timeout_seconds) as client:
            resp = await client.post(token_endpoint, data=data)
            resp.raise_for_status()
            token_data = resp.json()

        expires_in = token_data.get("expires_in")
        self._active_token = TokenBundle(
            access_token=token_data["access_token"],
            token_type=token_data.get("token_type", "Bearer"),
            refresh_token=token_data.get("refresh_token"),
            expires_at=time.time() + int(expires_in) if expires_in else None,
            scope=token_data.get("scope"),
        )
        return {
            "authenticated": True,
            "scope": self._active_token.scope,
            "expires_in": expires_in,
        }

    async def refresh_if_needed(self) -> Optional[str]:
        if not self._active_token:
            return None
        if not self._active_token.is_expired():
            return self._active_token.access_token
        if not self._active_token.refresh_token or not self._registered_client:
            self._active_token = None
            return None

        meta = await self.discover_metadata()
        token_endpoint = meta["authorization_server"]["token_endpoint"]
        data = {
            "grant_type": "refresh_token",
            "refresh_token": self._active_token.refresh_token,
            "client_id": self._registered_client["client_id"],
        }
        async with httpx.AsyncClient(timeout=mcp_config.timeout_seconds) as client:
            resp = await client.post(token_endpoint, data=data)
            if resp.status_code != 200:
                self._active_token = None
                return None
            token_data = resp.json()
            expires_in = token_data.get("expires_in")
            self._active_token = TokenBundle(
                access_token=token_data["access_token"],
                token_type=token_data.get("token_type", "Bearer"),
                refresh_token=token_data.get("refresh_token", self._active_token.refresh_token),
                expires_at=time.time() + int(expires_in) if expires_in else None,
                scope=token_data.get("scope"),
            )
            return self._active_token.access_token

    def logout(self) -> None:
        self._active_token = None
        self._pending_sessions.clear()

    @property
    def is_authenticated(self) -> bool:
        return bool(self._active_token and not self._active_token.is_expired())

    def get_public_status(self) -> dict[str, Any]:
        return {
            "authenticated": self.is_authenticated,
            "client_registered": bool(self._registered_client),
            "scope": self._active_token.scope if self._active_token else None,
            "redirect_uri": mcp_config.redirect_uri,
            "token_exposed_to_frontend": False,
        }


oauth_manager = SwiggyMCPOAuthManager()
