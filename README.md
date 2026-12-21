# Swiggy Campus Connect
### Good food. Better prices. Stronger campus connections.

A full-stack product innovation prototype built for **Swiggy Food for Thought 2.0**.

> **Important Prototype Notice:** Swiggy Campus Connect is an independent competition innovation prototype. It uses Swiggy-inspired orange branding for demonstration and is **not** an officially launched Swiggy product. Menu prices, proposed student offers, and cart checkout run in clearly labelled **DEMO MODE** until authenticated against the official Swiggy Food MCP server via OAuth 2.1 PKCE.

---

## Key Features

1. **Geographical Separation**
   - Initial food discovery location: **Udaipur, Rajasthan** (with city switcher supporting Indore, MP).
   - Campus community anchor: **NMIMS MPSTME, Indore** (Off. Super Corridor, Bada Bangarda, Near Gandhi Nagar).
   - Switching the discovery city never alters your campus community membership.
2. **Real Udaipur Venue Catalogue (Zero Fabricated Listings)**
   - 18 real Udaipur venues (restaurants, pure-veg eateries, South Indian spots, street food, cafes, bakeries, dessert outlets, heritage hotel dining) with sourced addresses & categories.
   - Unverified ratings, operating hours, and phone numbers are **honestly omitted** rather than invented.
   - No random photos are attached to real venues; neutral category-themed placeholders are shown until authorised images are uploaded via `/admin`.
3. **Student Savers & Budget Meal Matcher**
   - Dedicated under-₹99, under-₹149, under-₹199, pure veg, combo, and event package collections.
   - Natural-language budget recommendation engine separating base item prices from estimated GST/packaging & delivery fees.
4. **Plan With Friends (Events & Group Dining)**
   - 3-step Event Creation Wizard (birthday, hostel dinner, cafe meetup, farewell, group lunch, festival, food outing).
   - Shareable unique invite links (`/events/invite/:code`), RSVP (`Going` / `Maybe` / `Withdraw`), participant list, privacy visibility (`public` / `private`).
   - Group food planning: budget-matched restaurant comparison, dish voting, subtotal vs budget tracking, and cart handoff.
5. **Campus Community (NMIMS MPSTME, Indore)**
   - 6 focused communities with join/leave, tagged posts, likes, comments, save, share, content reporting, user blocking, and real-time WebSocket updates (`/ws/community`).
6. **BiteMate AI Assistant**
   - Floating chat drawer accessible across all main screens.
   - Intent detection, budget extraction, group-size parsing, veg/cuisine extraction, restaurant comparison, and event-plan prefill handoff.
   - Grounded strictly in actual DB records; supports optional server-side OpenAI or Gemini keys via `.env` with graceful local RAG fallback.
7. **Swiggy Food MCP Integration Architecture**
   - Backend-only OAuth 2.1 + PKCE (S256), RFC 8414 / RFC 9728 metadata discovery, RFC 7591 Dynamic Client Registration, and Streamable HTTP JSON-RPC 2.0 client targeting `https://mcp.swiggy.com/food`.
   - Dynamic `tools/list` discovery, retry logic, live/demo mode separation, and **explicit user confirmation gate** before any order submission.
8. **Protected Admin Panel (`/admin`)**
   - Strictly isolated from the student-facing homepage (no business analytics or admin charts appear on student home).
   - Manage venues, verify listings, upload authorised venue photos, add menu items & student deals, moderate content reports, inspect MCP logs.

---

## Live vs Simulated Integrations

| Integration / Capability | Status | Details |
| :--- | :--- | :--- |
| FastAPI REST API + Auth (JWT + PBKDF2) | **Live** | Real persisted backend operations |
| PostgreSQL / SQLite + Alembic Migrations | **Live** | SQLite locally, PostgreSQL on Render |
| Real-time Community WebSocket (`/ws/community`) | **Live** | Broadcasts new posts, likes, comments, RSVPs |
| Udaipur Venue Metadata (18 venues) | **Sourced** | Real venue names, categories, addresses; unverified ratings omitted |
| Menu Prices & Student Saver Deals | **Simulated (DEMO)** | Clearly labelled prototype demo prices |
| Swiggy MCP OAuth Metadata & Reachability Probe | **Live** | Verified against `https://mcp.swiggy.com` |
| Swiggy MCP Cart / Order Placement | **DEMO by default** | Switches to LIVE only after interactive user OAuth 2.1 PKCE login |
| BiteMate AI | **Grounded RAG fallback** | Uses OpenAI or Gemini if API key is configured server-side |

---

## Demo Accounts

| Role | Email | Password |
| :--- | :--- | :--- |
| **Student** (NMIMS MPSTME, Indore) | `aarav@nmims.edu.in` | `Campus@123` |
| **Student Peer** | `meera@nmims.edu.in` | `Campus@123` |
| **Admin** (`/admin`) | `admin@campusconnect.local` | `Admin@123` |

---

## Local Setup & Run Instructions

### 1. Backend (FastAPI + SQLAlchemy + SQLite/PostgreSQL)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

- Database tables & idempotent seed data are initialized cleanly on startup.
- Health check: `http://localhost:8000/api/health`
- Interactive OpenAPI docs: `http://localhost:8000/docs`

### 2. Frontend (React + Vite + TypeScript + Tailwind)

```bash
cd frontend
npm install
npm run dev
```

- App URL: `http://localhost:5173`
- Vite proxies `/api`, `/uploads`, and `/ws` directly to `http://localhost:8000`.

### 3. Running Automated Tests & Build

```bash
# Backend pytest suite
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Frontend TypeScript check + production build
cd frontend
npm run build
```

---

## Production Deployment

### Backend on Render (`render.yaml`)

1. Sign in to [Render](https://dashboard.render.com/) → **New +** → **Blueprint**.
2. Connect `Hemadri-eng/swiggy-campus-connect` (`main` branch).
3. Render automatically provisions:
   - PostgreSQL database: `swiggy-campus-connect-db`
   - FastAPI web service: `swiggy-campus-connect-api` (root dir `backend`, Python `3.12.7`, health check `/api/health`)
4. Set environment variables on the web service:
   - `BACKEND_URL`: your Render service URL (e.g., `https://swiggy-campus-connect-api.onrender.com`)
   - `FRONTEND_URL`: your Vercel production URL (e.g., `https://swiggy-campus-connect.vercel.app`)
   - `CORS_ORIGINS`: comma-separated allowed origins (include your Vercel URL)
   - Optional: `OPENAI_API_KEY` or `GEMINI_API_KEY` for live LLM responses in BiteMate

### Frontend on Vercel (`frontend/vercel.json`)

1. Sign in to [Vercel](https://vercel.com/) → **Add New…** → **Project**.
2. Import `Hemadri-eng/swiggy-campus-connect`.
3. Configure:
   - **Root Directory:** `frontend`
   - **Framework Preset:** Vite
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
4. Add environment variable:
   - `VITE_API_BASE_URL`: your Render backend URL (no trailing slash)
5. Deploy — `frontend/vercel.json` handles SPA routing rewrites automatically.

---

## Environment Variables Checklist

See [`.env.example`](.env.example), [`backend/.env.example`](backend/.env.example), and [`frontend/.env.example`](frontend/.env.example).

- **Backend:** `DATABASE_URL`, `SECRET_KEY` (or `JWT_SECRET`), `FRONTEND_URL`, `BACKEND_URL`, `CORS_ORIGINS`, `LLM_PROVIDER`, `OPENAI_API_KEY` (optional), `GEMINI_API_KEY` (optional), `SWIGGY_MCP_BASE_URL`, `SWIGGY_MCP_FOOD_URL`, `SWIGGY_MCP_REDIRECT_URI` (optional), `SWIGGY_MCP_DEFAULT_MODE`
- **Frontend:** `VITE_API_BASE_URL`

---

## Documentation Index

- [ARCHITECTURE.md](ARCHITECTURE.md) — System architecture, database schema, security & deployment guide
- [MCP_INTEGRATION.md](MCP_INTEGRATION.md) — Live-verified Swiggy Food MCP OAuth 2.1 PKCE & JSON-RPC integration details
- [TEST_RESULTS.md](TEST_RESULTS.md) — Functional test & build verification log
