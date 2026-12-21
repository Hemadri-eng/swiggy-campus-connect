# Architecture Overview — Swiggy Campus Connect

## System Topology

```text
React + Vite + TS + Tailwind (Vercel)
        │  REST (/api/*) + WebSocket (/ws/community)
        ▼
FastAPI Backend (Render / Railway / Cloud Run)
 ├── Auth & RBAC (PBKDF2-HMAC-SHA256 + HS256 JWT + Rate Limiting)
 ├── Service Layer (Restaurants, Events, Community, Deals, Profile, Admin)
 ├── BiteMate AI Engine (Intent/Budget/Group NLP + Grounded DB RAG + Optional OpenAI/Gemini)
 ├── Budget Recommendation Engine (Transparent price + est. taxes/delivery breakdown)
 ├── Swiggy Food MCP Adapter (OAuth 2.1 PKCE S256 + RFC 7591 DCR + Streamable HTTP JSON-RPC)
 │     ├── LIVE SWIGGY MODE → https://mcp.swiggy.com/food
 │     └── DEMO MODE        → Labelled sandbox cart & order preview (never fabricates live orders)
 └── SQLAlchemy 2.x ORM
       ├── SQLite (default local dev)
       └── PostgreSQL (production deployment)
```

## Project Layout

```text
backend/app/
  api/routes/          # auth, profile, locations, restaurants, deals, recommendations, events, community, assistant, mcp, notifications, admin
  core/                # config, security, deps, rate_limit
  database/            # session, seed (real Udaipur venues + NMIMS MPSTME Indore community)
  models/              # 27 relational SQLAlchemy tables with FKs, unique constraints & indexes
  schemas/             # Pydantic v2 validation models
  services/            # privacy-safe serializers, WebSocket broadcast manager
  integrations/
    swiggy_mcp/        # config, oauth, client, demo_adapter, service
  ai/
    bitemate/          # engine, llm_client
    recommendation/    # budget_engine
  tests/               # automated pytest acceptance suite

frontend/src/
  components/          # VenueImage, RestaurantCard, AuthModal, CartDrawer, BiteMateDrawer
  context/             # AppContext (auth, independent city vs campus state, cart, MCP status, toasts)
  layouts/             # AppLayout (responsive top nav + mobile bottom nav)
  pages/               # Home, Food, RestaurantDetail, StudentSavers, Events, EventDetail, Community, Profile, MCPIntegration, Admin
  services/            # typed fetch wrapper with JWT & session id
  types/               # shared TypeScript DTOs
```

## Database Schema Highlights

Core relational models: `locations`, `colleges`, `users`, `student_profiles`, `restaurants`, `restaurant_images`, `restaurant_menus`, `menu_items`, `student_deals`, `saved_restaurants`, `event_categories`, `events`, `event_participants`, `event_food_votes`, `communities`, `community_memberships`, `posts`, `comments`, `likes`, `saved_posts`, `content_reports`, `user_blocks`, `ai_conversations`, `ai_messages`, `order_references`, `notifications`, `mcp_connection_logs`.

### Migrations / Schema Updates
Alembic is configured in `backend/alembic.ini` and `backend/alembic/` (`0001_initial_schema.py`) and automatically normalizes Render's `postgres://` URLs. Production startup runs:

```bash
alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

To generate a new migration after changing `app/models/models.py`:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Security Controls

- **Password hashing:** `PBKDF2-HMAC-SHA256` with 310,000 iterations and per-user 16-byte random salt (`hmac.compare_digest`).
- **RBAC:** Admin routes require `role == "admin"`; student endpoints return 403 on unauthorized admin access.
- **Privacy separation:** `serialize_public_user` strips email addresses and private metadata from all community/event payloads.
- **MCP token isolation:** OAuth tokens and PKCE verifiers live exclusively inside backend memory and are never returned to the frontend.
- **Rate limiting:** Per-IP sliding-window middleware (`RateLimitMiddleware`) protects API routes.
- **Image upload validation:** Admin uploads verify extension allowlist (`.jpg`, `.jpeg`, `.png`, `.webp`) and 5 MB max size.
