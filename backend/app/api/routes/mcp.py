"""Swiggy Food MCP integration endpoints (OAuth 2.1 PKCE, dynamic tools, cart & confirmed handoff)."""
from typing import Optional
from urllib.parse import quote
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import get_optional_user
from app.database.session import get_db
from app.integrations.swiggy_mcp.demo_adapter import demo_cart_store
from app.integrations.swiggy_mcp.service import mcp_service
from app.models.models import MCPConnectionLog, User
from app.schemas.schemas import MCPCartAddRequest, MCPModeRequest, MCPOrderConfirmRequest

router = APIRouter(prefix="/mcp", tags=["Swiggy Food MCP"])


def _cart_key(user: Optional[User], session_id: Optional[str]) -> str:
    if user:
        return f"user:{user.id}"
    return f"anon:{session_id or 'default'}"


@router.get("/status")
def get_mcp_status():
    return mcp_service.get_status()


@router.post("/probe")
async def probe_mcp_server(db: Session = Depends(get_db)):
    probe = await mcp_service.probe_and_log(db)
    return {"probe": probe, "status": mcp_service.get_status()}


@router.get("/metadata")
async def discover_mcp_metadata(force: bool = False):
    try:
        return await mcp_service.oauth.discover_metadata(force=force)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Unable to fetch Swiggy MCP OAuth metadata: {exc}")


@router.get("/tools")
async def list_mcp_tools():
    try:
        return await mcp_service.get_tools()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.post("/mode")
def switch_mcp_mode(payload: MCPModeRequest, db: Session = Depends(get_db)):
    try:
        return mcp_service.set_mode(payload.mode, db=db)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/auth/start")
async def start_swiggy_oauth(db: Session = Depends(get_db)):
    try:
        res = await mcp_service.oauth.build_authorization_url()
        db.add(MCPConnectionLog(mode="live", event="oauth_start", status="pending", detail="OAuth 2.1 PKCE S256 URL generated."))
        db.commit()
        return res
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not start Swiggy OAuth 2.1 PKCE flow: {exc}")


@router.get("/auth/callback")
async def swiggy_oauth_callback(
    request: Request,
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db),
):
    wants_html = "text/html" in (request.headers.get("accept") or "").lower()
    frontend_base = settings.FRONTEND_URL.rstrip("/")
    try:
        result = await mcp_service.oauth.exchange_code(code=code, state=state)
        mcp_service.set_mode("live", db=db)
        db.add(MCPConnectionLog(mode="live", event="oauth_callback", status="ok", detail="Swiggy OAuth 2.1 token exchanged server-side."))
        db.commit()
        if wants_html and frontend_base:
            return RedirectResponse(url=f"{frontend_base}/integrations?oauth=connected", status_code=302)
        return {"message": "Swiggy Food MCP connected successfully in LIVE SWIGGY MODE.", **result}
    except Exception as exc:
        if wants_html and frontend_base:
            return RedirectResponse(url=f"{frontend_base}/integrations?oauth=error&detail={quote(str(exc)[:180])}", status_code=302)
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/auth/logout")
def logout_swiggy_oauth(db: Session = Depends(get_db)):
    mcp_service.oauth.logout()
    mcp_service.set_mode("demo", db=db)
    return {"message": "Disconnected from Swiggy Food MCP and returned to DEMO MODE.", "status": mcp_service.get_status()}


@router.get("/search")
async def mcp_search_restaurants(query: str = Query(...), address_id: Optional[str] = Query(default=None)):
    try:
        return await mcp_service.search_restaurants(query=query, address_id=address_id)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.get("/cart")
def get_cart(
    session_id: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
):
    return demo_cart_store.get_cart(_cart_key(current_user, session_id))


@router.post("/cart/items")
def add_cart_item(
    payload: MCPCartAddRequest,
    session_id: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
):
    return demo_cart_store.add_item(
        cart_key=_cart_key(current_user, session_id),
        restaurant_id=payload.restaurant_id,
        restaurant_name=payload.restaurant_name,
        item_id=payload.item_id,
        item_name=payload.item_name,
        price=payload.price,
        quantity=payload.quantity,
        is_veg=payload.is_veg,
    )


@router.post("/cart/apply-demo-coupon")
def apply_demo_coupon(
    code: str = Query(...),
    session_id: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
):
    key = _cart_key(current_user, session_id)
    cart = demo_cart_store._carts.get(key)
    if not cart:
        raise HTTPException(status_code=400, detail="Add items to the demo cart first.")
    cart["coupon_applied"] = code.strip().upper()
    return demo_cart_store.get_cart(key)


@router.delete("/cart")
def clear_cart(
    session_id: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
):
    return demo_cart_store.clear_cart(_cart_key(current_user, session_id))


@router.post("/cart/confirm-order")
async def confirm_order_handoff(
    payload: MCPOrderConfirmRequest,
    session_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    try:
        return await mcp_service.confirm_order(
            cart_key=_cart_key(current_user, session_id),
            user_id=current_user.id if current_user else None,
            explicit_confirmation=payload.explicit_confirmation,
            address_id=payload.address_id,
            payment_method=payload.payment_method,
            note=payload.note,
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
