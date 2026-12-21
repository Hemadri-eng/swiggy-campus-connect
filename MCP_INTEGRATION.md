# Swiggy Food MCP Integration Documentation

Swiggy Campus Connect integrates with the official **Swiggy Builders Club Food MCP** server (`https://mcp.swiggy.com/food`) strictly on the backend.

## Live-Verified Endpoint Probe Results

Verified directly during development:

1. **`GET https://mcp.swiggy.com/.well-known/oauth-authorization-server` → `200 OK`**
   - `issuer`: `https://mcp.swiggy.com/auth`
   - `authorization_endpoint`: `https://mcp.swiggy.com/auth/authorize`
   - `token_endpoint`: `https://mcp.swiggy.com/auth/token`
   - `registration_endpoint`: `https://mcp.swiggy.com/auth/register` (RFC 7591 Dynamic Client Registration)
   - `code_challenge_methods_supported`: `["S256"]`
   - `scopes_supported`: `["mcp:tools", "mcp:resources", "mcp:prompts"]`
2. **`GET https://mcp.swiggy.com/.well-known/oauth-protected-resource` → `200 OK`**
   - `resource`: `https://mcp.swiggy.com`
   - `authorization_servers`: `["https://mcp.swiggy.com/auth"]`
   - `bearer_methods_supported`: `["header"]`
3. **`POST https://mcp.swiggy.com/food` (unauthenticated `initialize`) → `401 Unauthorized`**
   - `WWW-Authenticate: Bearer realm="mcp", resource_metadata="https://mcp.swiggy.com/.well-known/oauth-protected-resource"`
   - Body: `{"error": "invalid_token", "error_description": "Authentication required"}`

## Integration Flow (`backend/app/integrations/swiggy_mcp/`)

1. **Metadata discovery (`oauth.py`)**: Fetches and caches RFC 8414 & RFC 9728 metadata.
2. **Dynamic Client Registration (`oauth.py`)**: Registers `Swiggy Campus Connect Prototype` via `POST /auth/register` when no `client_id` is stored.
3. **OAuth 2.1 + PKCE (`oauth.py`)**: Generates cryptographic `code_verifier` + `S256` `code_challenge`, opens user browser consent, and exchanges the code server-side at `/api/mcp/auth/callback`.
4. **Streamable HTTP JSON-RPC 2.0 (`client.py`)**: Sends `initialize`, discovers available tools dynamically via `tools/list`, validates tool names before `tools/call`, and applies exponential-backoff retries on transient 5xx/network errors.
5. **Operating Modes (`service.py`)**:
   - **LIVE SWIGGY MODE**: Active only when OAuth 2.1 session is authenticated and mode is set to `live`.
   - **DEMO MODE**: Clearly labelled simulated cart & proposed offers (`demo_adapter.py`). Never mixes simulated data with live responses without tagging `source_mode`.
6. **Order Safety Gate**: `POST /api/mcp/cart/confirm-order` strictly rejects any request where `explicit_confirmation` is not `true` (`400 Bad Request`). In DEMO MODE, it saves an `OrderReference` with `status="preview"` and never fabricates a live order placement.

## Inspecting Live Diagnostics

Open `http://localhost:5173/integrations` to:
- Run a live non-authenticated reachability probe against `https://mcp.swiggy.com/food`
- Inspect live RFC 8414/9728 OAuth metadata JSON
- Toggle between DEMO MODE and LIVE MODE
- Start OAuth 2.1 PKCE consent flow
- View discovered (or documented reference) MCP tool list
