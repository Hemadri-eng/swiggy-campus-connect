# Functional Test & Verification Results

Date: 2026-12-20

## 1. Automated Backend Acceptance Suite (`pytest`)
Command: `cd backend && .\.venv\Scripts\python.exe -m pytest -v`
Result: **9 passed, 0 failed** (10.62s)

| Test | Status | Coverage |
| :--- | :--- | :--- |
| `test_health_and_geographical_separation` | PASS | Udaipur default discovery location kept separate from NMIMS MPSTME, Indore campus |
| `test_register_login_and_profile_update` | PASS | Registration, PBKDF2 hashing, JWT login, profile editing |
| `test_udaipur_restaurant_discovery_and_filters` | PASS | 18 Udaipur venues, category/veg/price filters, menu details, no fabricated ratings |
| `test_student_savers_and_budget_engine` | PASS | Under-₹99 deals, natural-language ₹150 veg dinner budget matcher + explanations |
| `test_bitemate_ai_assistant` | PASS | Intent detection, budget extraction, birthday party planning (6 friends / ₹2,000) |
| `test_events_create_invite_rsvp_and_food_plan` | PASS | Event creation, invite code lookup, RSVP, dish voting, group food subtotal |
| `test_community_post_like_comment_and_save_restaurant` | PASS | Community listing, posting, like toggle, commenting, saving restaurants |
| `test_mcp_status_demo_cart_and_explicit_confirmation_guard` | PASS | Demo mode isolation, token non-exposure, explicit confirmation required (`400` without checkbox) |
| `test_admin_rbac_and_crud` | PASS | Student blocked from `/api/admin/*` (`403`), Admin succeeds (`200`) |

## 2. Live Swiggy Food MCP Verification
- `GET http://127.0.0.1:8000/api/mcp/metadata` → **200 OK** (returned live RFC 8414 & RFC 9728 JSON from `https://mcp.swiggy.com`)
- `POST http://127.0.0.1:8000/api/mcp/probe` → **200 OK** (`reachable: true`, `http_status: 401`, `requires_oauth: true`, `www_authenticate: Bearer realm="mcp", resource_metadata="https://mcp.swiggy.com/.well-known/oauth-protected-resource"`)

**Note on Authenticated Live Orders:** Full end-to-end `place_food_order` via Swiggy Food MCP requires an interactive browser OAuth 2.1 PKCE phone/OTP user login (`Connect Swiggy Account` inside `/integrations`). Until authenticated, the app cleanly operates in **DEMO MODE** and never fabricates live orders.

## 3. Frontend Typecheck & Production Build
Command: `cd frontend && npm run build` (`tsc -b && vite build`)
Result: **0 errors**, built cleanly (`1955 modules transformed`, `dist/assets/index-Ca4Ndgdb.js 453.09 kB | gzip: 130.05 kB`).

## 4. Known Runtime Notes
- Both local servers were started and verified running:
  - Frontend: `http://127.0.0.1:5173`
  - Backend API: `http://127.0.0.1:8000` (Swagger UI at `/docs`)
