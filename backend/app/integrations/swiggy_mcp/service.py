"""Unified Swiggy Food MCP Service facade supporting LIVE vs DEMO mode."""
from typing import Any, Optional
from sqlalchemy.orm import Session

from app.core.config import settings
from app.integrations.swiggy_mcp.client import MCPClientError, SwiggyFoodMCPClient
from app.integrations.swiggy_mcp.config import mcp_config
from app.integrations.swiggy_mcp.demo_adapter import DOCUMENTED_TOOL_CATALOG, demo_cart_store
from app.integrations.swiggy_mcp.oauth import oauth_manager
from app.models.models import MCPConnectionLog, OrderReference


class SwiggyMCPService:
    def __init__(self) -> None:
        self.oauth = oauth_manager
        self.client = SwiggyFoodMCPClient(self.oauth)
        self._mode: str = settings.SWIGGY_MCP_DEFAULT_MODE if settings.SWIGGY_MCP_DEFAULT_MODE in ("demo", "live") else "demo"

    @property
    def mode(self) -> str:
        return self._mode

    def set_mode(self, new_mode: str, db: Optional[Session] = None) -> dict[str, Any]:
        if new_mode not in ("demo", "live"):
            raise ValueError("Mode must be 'demo' or 'live'.")
        self._mode = new_mode
        if db:
            db.add(MCPConnectionLog(
                mode=new_mode,
                event="mode_switch",
                status="ok",
                detail=f"Switched integration operating mode to {new_mode.upper()}.",
            ))
            db.commit()
        return self.get_status()

    def get_status(self) -> dict[str, Any]:
        live_ready = self.oauth.is_authenticated
        effective_mode = "live" if (self._mode == "live" and live_ready) else "demo"
        return {
            "requested_mode": self._mode,
            "effective_mode": effective_mode,
            "is_live": effective_mode == "live",
            "mode_label": "LIVE SWIGGY MODE" if effective_mode == "live" else "DEMO MODE (Simulated Data)",
            "endpoint": mcp_config.food_endpoint,
            "oauth": self.oauth.get_public_status(),
            "discovered_tools_count": len(self.client.cached_tools),
            "last_probe": self.client.last_probe,
            "note": (
                "Connected to official Swiggy Food MCP server."
                if effective_mode == "live"
                else "Using clearly labelled simulated workflows. Authenticate with Swiggy OAuth 2.1 PKCE to enable LIVE SWIGGY MODE."
            ),
        }

    async def probe_and_log(self, db: Session) -> dict[str, Any]:
        probe = await self.client.probe_endpoint()
        db.add(MCPConnectionLog(
            mode=self._mode,
            event="endpoint_probe",
            status="ok" if probe.get("reachable") else "error",
            detail=str(probe),
        ))
        db.commit()
        return probe

    async def get_tools(self) -> dict[str, Any]:
        if self._mode == "live" and self.oauth.is_authenticated:
            tools = await self.client.discover_tools()
            return {
                "source_mode": "live",
                "is_live": True,
                "tools": tools,
                "count": len(tools),
            }
        return {
            "source_mode": "demo",
            "is_live": False,
            "note": "Documented tool reference from Swiggy Builders Club (https://mcp.swiggy.com/). Connect OAuth to discover live schemas dynamically.",
            "tools": DOCUMENTED_TOOL_CATALOG,
            "count": len(DOCUMENTED_TOOL_CATALOG),
        }

    async def search_restaurants(self, query: str, address_id: Optional[str] = None) -> dict[str, Any]:
        if self._mode == "live" and self.oauth.is_authenticated:
            if not address_id:
                addr_res = await self.client.call_tool("get_addresses", {})
                return {
                    "source_mode": "live",
                    "is_live": True,
                    "requires_address_selection": True,
                    "addresses": addr_res,
                }
            res = await self.client.call_tool("search_restaurants", {"addressId": address_id, "query": query})
            return {"source_mode": "live", "is_live": True, "result": res}
        return {
            "source_mode": "demo",
            "is_live": False,
            "message": "LIVE Swiggy MCP session is not active. Showing local database listings labelled as demo menu data.",
            "result": None,
        }

    async def get_menu(self, restaurant_id: str) -> dict[str, Any]:
        if self._mode == "live" and self.oauth.is_authenticated:
            tool = "get_restaurant_menu" if self.client.has_tool("get_restaurant_menu") else "get_menu"
            res = await self.client.call_tool(tool, {"restaurantId": restaurant_id})
            return {"source_mode": "live", "is_live": True, "result": res}
        return {
            "source_mode": "demo",
            "is_live": False,
            "message": "Connect Swiggy OAuth 2.1 to retrieve live Swiggy menus.",
            "result": None,
        }

    async def confirm_order(
        self,
        cart_key: str,
        user_id: Optional[int],
        explicit_confirmation: bool,
        address_id: Optional[str],
        payment_method: str,
        note: Optional[str],
        db: Session,
    ) -> dict[str, Any]:
        if not explicit_confirmation:
            raise ValueError("Explicit user confirmation is strictly required before submitting any order.")

        if self._mode == "live" and self.oauth.is_authenticated:
            try:
                res = await self.client.call_tool(
                    "place_food_order",
                    {"addressId": address_id or "", "paymentMethod": payment_method},
                )
                order_ref = OrderReference(
                    user_id=user_id,
                    mode="live",
                    status="submitted_live",
                    note=note or "Submitted via authenticated Swiggy Food MCP.",
                    items_snapshot=[{"raw_response": str(res)[:500]}],
                )
                db.add(order_ref)
                db.commit()
                return {
                    "source_mode": "live",
                    "is_live": True,
                    "status": "submitted_live",
                    "result": res,
                    "order_reference_id": order_ref.id,
                }
            except MCPClientError as exc:
                raise RuntimeError(str(exc))

        # DEMO MODE: Never fabricate a real order placement!
        cart = demo_cart_store.get_cart(cart_key)
        if not cart["items"]:
            raise ValueError("Your demo cart is empty. Add items before previewing an order.")

        order_ref = OrderReference(
            user_id=user_id,
            restaurant_id=cart.get("restaurant_id"),
            mode="demo",
            items_snapshot=cart["items"],
            subtotal=cart["subtotal"],
            taxes_and_charges=round(cart["taxes_and_packaging_estimate"] + cart["delivery_fee_estimate"], 2),
            discount=cart["discount"],
            total=cart["total_estimate"],
            status="preview",
            note=note or "DEMO PREVIEW ONLY — No real Swiggy order was placed.",
        )
        db.add(order_ref)
        db.commit()
        db.refresh(order_ref)

        return {
            "source_mode": "demo",
            "is_live": False,
            "status": "demo_preview_saved",
            "order_reference_id": order_ref.id,
            "summary": cart,
            "message": (
                "Order preview saved in DEMO MODE. No real food order was placed and no payment was charged. "
                "Authenticate Swiggy Food MCP (OAuth 2.1 PKCE) to place a real order."
            ),
        }


mcp_service = SwiggyMCPService()
