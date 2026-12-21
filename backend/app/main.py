"""FastAPI Application Entrypoint for Swiggy Campus Connect."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import UPLOADS_DIR, settings
from app.core.rate_limit import RateLimitMiddleware
from app.database.seed import seed_database
from app.database.session import Base, SessionLocal, engine
from app.services.ws_manager import ws_manager


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Create tables & idempotently seed verified Udaipur + NMIMS MPSTME Indore prototype dataset
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Swiggy Campus Connect API",
    description=(
        "Product innovation prototype for Swiggy Food for Thought 2.0. "
        "Combines affordable student food discovery (Udaipur), NMIMS MPSTME Indore campus community, "
        "event planning ('Plan With Friends'), BiteMate AI Assistant, and Swiggy Food MCP integration."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware, max_requests=240, window_seconds=60)

# Serve authorised uploaded images
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# REST API routes
app.include_router(api_router)


@app.websocket("/ws/community")
async def community_websocket(websocket: WebSocket):
    """Real-time feed & event RSVP broadcast stream."""
    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


@app.get("/")
def root():
    return {
        "product": "Swiggy Campus Connect",
        "tagline": "Good food. Better prices. Stronger campus connections.",
        "notice": "Innovation prototype for Swiggy Food for Thought 2.0 (not an officially launched Swiggy product).",
        "docs": "/docs",
    }
