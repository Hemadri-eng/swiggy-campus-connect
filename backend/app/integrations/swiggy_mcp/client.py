"""Streamable HTTP JSON-RPC 2.0 client for Swiggy Food MCP.

Implements:
- Protocol handshake (`initialize`)
- Dynamic tool discovery (`tools/list`)
- Validated tool execution (`tools/call`)
- Retry with exponential backoff on transient network failures
- Response normalization & connection health probing
"""
import asyncio
import itertools
from typing import Any, Optional

import httpx

from app.integrations.swiggy_mcp.config import mcp_config
from app.integrations.swiggy_mcp.oauth import SwiggyMCPOAuthManager


class MCPClientError(Exception):
    """Raised when Swiggy Food MCP returns a protocol or transport error."""


class SwiggyFoodMCPClient:
    def __init__(self, oauth: SwiggyMCPOAuthManager) -> None:
        self.oauth = oauth
        self._id_counter = itertools.count(1)
        self._discovered_tools: list[dict[str, Any]] = []
        self._initialized: bool = False
        self._last_probe_result: Optional[dict[str, Any]] = None

    async def _post_rpc(self, method: str, params: dict[str, Any], require_auth: bool = True) -> dict[str, Any]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "SwiggyCampusConnect/1.0",
        }
        if require_auth:
            token = await self.oauth.refresh_if_needed()
            if not token:
                raise MCPClientError("Not authenticated with Swiggy Food MCP. Complete OAuth 2.1 login first.")
            headers["Authorization"] = f"Bearer {token}"

        payload = {
            "jsonrpc": "2.0",
            "id": next(self._id_counter),
            "method": method,
            "params": params,
        }

        last_exc: Optional[Exception] = None
        for attempt in range(mcp_config.max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=mcp_config.timeout_seconds) as client:
                    resp = await client.post(mcp_config.food_endpoint, json=payload, headers=headers)
                    if resp.status_code == 401:
                        raise MCPClientError("Swiggy MCP rejected token (401 Unauthorized). Re-authentication required.")
                    if resp.status_code >= 500 and attempt < mcp_config.max_retries:
                        await asyncio.sleep(0.5 * (2 ** attempt))
                        continue
                    resp.raise_for_status()
                    data = resp.json()
                    if "error" in data:
                        raise MCPClientError(f"MCP RPC error: {data['error']}")
                    return data.get("result", {})
            except (httpx.TimeoutException, httpx.ConnectError) as exc:
                last_exc = exc
                if attempt < mcp_config.max_retries:
                    await asyncio.sleep(0.5 * (2 ** attempt))
                    continue
        raise MCPClientError(f"Failed to contact Swiggy Food MCP endpoint: {last_exc}")

    async def probe_endpoint(self) -> dict[str, Any]:
        """Non-authenticated reachability check to verify live MCP server status."""
        try:
            async with httpx.AsyncClient(timeout=mcp_config.timeout_seconds) as client:
                resp = await client.post(
                    mcp_config.food_endpoint,
                    json={
                        "jsonrpc": "2.0",
                        "id": 0,
                        "method": "initialize",
                        "params": {
                            "protocolVersion": "2024-11-05",
                            "capabilities": {},
                            "clientInfo": {"name": mcp_config.client_name, "version": "1.0.0"},
                        },
                    },
                    headers={
                        "Content-Type": "application/json",
                        "Accept": "application/json, text/event-stream",
                        "User-Agent": "SwiggyCampusConnect/1.0",
                    },
                )
            self._last_probe_result = {
                "endpoint": mcp_config.food_endpoint,
                "reachable": True,
                "http_status": resp.status_code,
                "requires_oauth": resp.status_code == 401,
                "www_authenticate": resp.headers.get("www-authenticate"),
            }
            return self._last_probe_result
        except Exception as exc:
            self._last_probe_result = {
                "endpoint": mcp_config.food_endpoint,
                "reachable": False,
                "error": str(exc),
            }
            return self._last_probe_result

    async def initialize(self) -> dict[str, Any]:
        result = await self._post_rpc(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": mcp_config.client_name, "version": "1.0.0"},
            },
        )
        self._initialized = True
        return result

    async def discover_tools(self, force: bool = False) -> list[dict[str, Any]]:
        if self._discovered_tools and not force:
            return self._discovered_tools
        if not self._initialized:
            await self.initialize()
        result = await self._post_rpc("tools/list", {})
        tools = result.get("tools", [])
        if not isinstance(tools, list):
            raise MCPClientError("Invalid tools/list response schema from MCP server.")
        self._discovered_tools = tools
        return tools

    def has_tool(self, tool_name: str) -> bool:
        return any(t.get("name") == tool_name for t in self._discovered_tools)

    async def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if not self._discovered_tools:
            await self.discover_tools()
        if not self.has_tool(tool_name):
            available = [t.get("name") for t in self._discovered_tools]
            raise MCPClientError(
                f"Tool '{tool_name}' was not advertised by the connected Swiggy MCP server. "
                f"Discovered tools: {available}"
            )
        return await self._post_rpc("tools/call", {"name": tool_name, "arguments": arguments})

    @property
    def cached_tools(self) -> list[dict[str, Any]]:
        return self._discovered_tools

    @property
    def last_probe(self) -> Optional[dict[str, Any]]:
        return self._last_probe_result
