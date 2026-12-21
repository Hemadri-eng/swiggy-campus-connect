"""Clearly labelled DEMO MODE adapter for Swiggy Food MCP workflows.

Never mixes simulated output with live Swiggy MCP data without explicit
`source_mode="demo"` tagging. Never fabricates live order placements.
"""
from typing import Any


# Reference catalogue matching documented Swiggy Food MCP tool categories (NOT live discovery)
DOCUMENTED_TOOL_CATALOG = [
    {"name": "get_addresses", "category": "location", "description": "List saved delivery addresses (documented in Swiggy Food MCP)."},
    {"name": "create_address", "category": "location", "description": "Create a saved delivery address (documented)."},
    {"name": "search_restaurants", "category": "discovery", "description": "Search open restaurants by addressId & query (documented)."},
    {"name": "search_menu", "category": "menu", "description": "Search dishes across restaurants (documented)."},
    {"name": "get_restaurant_menu", "category": "menu", "description": "Fetch menu items & variants for a restaurant (documented)."},
    {"name": "get_food_cart", "category": "cart", "description": "Inspect server-side cart contents (documented)."},
    {"name": "update_food_cart", "category": "cart", "description": "Replace cart contents with selected items (documented)."},
    {"name": "flush_food_cart", "category": "cart", "description": "Clear the active food cart (documented)."},
    {"name": "fetch_food_coupons", "category": "coupons", "description": "Retrieve eligible Swiggy coupons (documented)."},
    {"name": "apply_food_coupon", "category": "coupons", "description": "Apply a coupon code to the cart (documented)."},
    {"name": "place_food_order", "category": "order", "description": "Finalize order after explicit user confirmation (documented)."},
    {"name": "track_food_order", "category": "order", "description": "Track active delivery fulfillment status (documented)."},
]


class DemoCartStore:
    """In-memory per-user simulated cart for DEMO MODE prototyping."""

    def __init__(self) -> None:
        self._carts: dict[str, dict[str, Any]] = {}

    def get_cart(self, cart_key: str) -> dict[str, Any]:
        cart = self._carts.get(cart_key)
        if not cart:
            return {
                "source_mode": "demo",
                "is_live": False,
                "label": "DEMO SANDBOX CART (Simulated — no real Swiggy order)",
                "restaurant_id": None,
                "restaurant_name": None,
                "items": [],
                "subtotal": 0.0,
                "taxes_and_packaging_estimate": 0.0,
                "delivery_fee_estimate": 0.0,
                "discount": 0.0,
                "total_estimate": 0.0,
                "coupon_applied": None,
                "available_demo_coupons": [],
            }
        return self._recalculate(cart)

    def add_item(
        self,
        cart_key: str,
        restaurant_id: int,
        restaurant_name: str,
        item_id: str,
        item_name: str,
        price: float,
        quantity: int,
        is_veg: bool,
    ) -> dict[str, Any]:
        cart = self._carts.get(cart_key)
        if not cart or cart.get("restaurant_id") != restaurant_id:
            cart = {
                "source_mode": "demo",
                "is_live": False,
                "label": "DEMO SANDBOX CART (Simulated — no real Swiggy order)",
                "restaurant_id": restaurant_id,
                "restaurant_name": restaurant_name,
                "items": [],
                "coupon_applied": None,
            }
            self._carts[cart_key] = cart

        existing = next((i for i in cart["items"] if i["item_id"] == item_id), None)
        if existing:
            existing["quantity"] += quantity
        else:
            cart["items"].append({
                "item_id": item_id,
                "item_name": item_name,
                "price": float(price),
                "quantity": int(quantity),
                "is_veg": is_veg,
            })
        return self._recalculate(cart)

    def clear_cart(self, cart_key: str) -> dict[str, Any]:
        self._carts.pop(cart_key, None)
        return self.get_cart(cart_key)

    @staticmethod
    def _recalculate(cart: dict[str, Any]) -> dict[str, Any]:
        subtotal = round(sum(i["price"] * i["quantity"] for i in cart["items"]), 2)
        taxes = round(subtotal * 0.05, 2) if subtotal > 0 else 0.0
        delivery = 25.0 if subtotal > 0 and subtotal < 249 else (15.0 if subtotal >= 249 else 0.0)
        discount = 0.0
        coupons = [
            {
                "code": "CAMPUS_DEMO30",
                "label": "₹30 off above ₹149 (Proposed Demo Coupon — not live)",
                "eligible": subtotal >= 149,
            }
        ]
        if cart.get("coupon_applied") == "CAMPUS_DEMO30" and subtotal >= 149:
            discount = 30.0
        total = round(max(0.0, subtotal + taxes + delivery - discount), 2)
        return {
            **cart,
            "subtotal": subtotal,
            "taxes_and_packaging_estimate": taxes,
            "delivery_fee_estimate": delivery,
            "discount": discount,
            "total_estimate": total,
            "available_demo_coupons": coupons,
        }


demo_cart_store = DemoCartStore()
