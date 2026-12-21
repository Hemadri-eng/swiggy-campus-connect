"""Automated functional acceptance tests for Swiggy Campus Connect backend."""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _login(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def test_health_and_geographical_separation(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    health_data = health.json()
    assert health_data["status"] == "ok"
    assert health_data["database"] == "ok"
    locs = client.get("/api/locations").json()
    cols = client.get("/api/colleges").json()
    assert any(l["slug"] == "udaipur" and l["is_default"] for l in locs)
    assert any(l["slug"] == "indore" for l in locs)
    assert any(c["slug"] == "nmims-mpstme-indore" and c["city"] == "Indore" for c in cols)


def test_register_login_and_profile_update(client):
    email = "teststudent@nmims.edu.in"
    reg = client.post("/api/auth/register", json={
        "email": email,
        "password": "Password@123",
        "full_name": "Test Student",
        "course": "B.Tech AI",
        "year": "2nd Year",
        "dietary_preference": "veg",
    })
    assert reg.status_code in (201, 400)
    token = _login(client, email, "Password@123")
    headers = {"Authorization": f"Bearer {token}"}
    me = client.get("/api/profile", headers=headers)
    assert me.status_code == 200
    assert me.json()["profile"]["college_name"] == "NMIMS MPSTME, Indore"
    assert me.json()["profile"]["discovery_location_slug"] == "udaipur"

    upd = client.put("/api/profile", headers=headers, json={"bio": "Love budget dosas!", "budget_preference": 140})
    assert upd.status_code == 200
    assert upd.json()["profile"]["bio"] == "Love budget dosas!"


def test_udaipur_restaurant_discovery_and_filters(client):
    res = client.get("/api/restaurants?location=udaipur")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 15
    names = [r["name"] for r in data["results"]]
    assert "Natraj Dining Hall and Restaurant" in names
    # No fabricated unverified ratings!
    for r in data["results"]:
        assert r["rating"] is None or r["rating_verified"] is True

    cafes = client.get("/api/restaurants?location=udaipur&category=cafes").json()
    assert cafes["total"] >= 2

    veg_under_150 = client.get("/api/restaurants?location=udaipur&veg_only=true&max_price=150").json()
    assert veg_under_150["total"] >= 3

    detail = client.get(f"/api/restaurants/{data['results'][0]['id']}").json()
    assert "menus" in detail


def test_student_savers_and_budget_engine(client):
    deals = client.get("/api/deals?location=udaipur&deal_type=under_99").json()
    assert deals["count"] >= 2
    assert all(d["deal_price"] <= 99 for d in deals["deals"])

    rec = client.post("/api/recommendations/budget", json={
        "query": "I have ₹150. I want a filling vegetarian dinner.",
        "location_slug": "udaipur",
    }).json()
    assert rec["parsed_intent"]["per_person_budget"] == 150
    assert rec["parsed_intent"]["veg_only"] is True
    assert rec["count"] >= 1
    assert rec["recommendations"][0]["item_price"] <= 150
    assert len(rec["recommendations"][0]["reasons"]) >= 1


def test_bitemate_ai_assistant(client):
    r1 = client.post("/api/assistant/chat", json={
        "message": "Find good vegetarian food under ₹150 in Udaipur.",
        "location_slug": "udaipur",
    })
    assert r1.status_code == 200
    body = r1.json()
    assert body["intent"] == "budget_meal"
    assert len(body["recommended_dishes"]) >= 1

    r2 = client.post("/api/assistant/chat", json={
        "message": "Find a restaurant for a birthday party with a budget of ₹2,000 for 6 friends.",
        "location_slug": "udaipur",
    }).json()
    assert r2["intent"] == "event_planning"
    assert r2["event_suggestion"]["expected_participants"] == 6
    assert r2["event_suggestion"]["total_budget"] == 2000


def test_events_create_invite_rsvp_and_food_plan(client):
    token = _login(client, "aarav@nmims.edu.in", "Campus@123")
    headers = {"Authorization": f"Bearer {token}"}

    ev = client.post("/api/events", headers=headers, json={
        "title": "Pytest Hostel Pizza Night",
        "category": "hostel_dinner",
        "event_date": "2026-12-31",
        "event_time": "20:00",
        "location_text": "Fatehpura, Udaipur",
        "expected_participants": 5,
        "total_budget": 1000,
        "veg_requirement": "veg_only",
        "visibility": "public",
    })
    assert ev.status_code == 201, ev.text
    ev_data = ev.json()
    ev_id = ev_data["id"]
    invite = ev_data["invite_code"]
    assert ev_data["per_person_budget"] == 200

    by_inv = client.get(f"/api/events/invite/{invite}")
    assert by_inv.status_code == 200
    assert by_inv.json()["id"] == ev_id

    rsvp = client.post(f"/api/events/{ev_id}/rsvp", headers=headers, json={"rsvp_status": "going", "dietary_note": "Veg"})
    assert rsvp.status_code == 200

    vote = client.post(f"/api/events/{ev_id}/food-votes", headers=headers, json={"dish_name": "Masala Dosa", "estimated_price": 89, "quantity": 2})
    assert vote.status_code == 200

    plan = client.get(f"/api/events/{ev_id}/food-plan")
    assert plan.status_code == 200
    assert plan.json()["estimated_group_subtotal"] == 178


def test_community_post_like_comment_and_save_restaurant(client):
    token = _login(client, "aarav@nmims.edu.in", "Campus@123")
    headers = {"Authorization": f"Bearer {token}"}

    comms = client.get("/api/community/communities", headers=headers).json()
    assert len(comms) >= 5

    post = client.post("/api/community/posts", headers=headers, json={
        "community_id": comms[0]["id"],
        "post_type": "discussion",
        "title": "Late night chai spots?",
        "content": "Any recommendations near Fateh Sagar?",
    })
    assert post.status_code == 201
    pid = post.json()["id"]

    like = client.post(f"/api/community/posts/{pid}/like", headers=headers)
    assert like.status_code == 200
    assert like.json()["liked"] is True

    cm = client.post(f"/api/community/posts/{pid}/comments", headers=headers, json={"content": "Try Kulhad coffee at the lake!"})
    assert cm.status_code == 201

    rest_id = client.get("/api/restaurants?location=udaipur").json()["results"][0]["id"]
    save = client.post(f"/api/restaurants/{rest_id}/save", headers=headers)
    assert save.status_code == 200


def test_mcp_status_demo_cart_and_explicit_confirmation_guard(client):
    status = client.get("/api/mcp/status").json()
    assert status["effective_mode"] == "demo"
    assert status["oauth"]["token_exposed_to_frontend"] is False

    tools = client.get("/api/mcp/tools").json()
    assert tools["count"] >= 6

    add = client.post("/api/mcp/cart/items?session_id=pytest_s1", json={
        "restaurant_id": 1,
        "restaurant_name": "Natraj Dining Hall and Restaurant",
        "item_id": "demo-1",
        "item_name": "Mini Dal Baati Plate (Demo)",
        "price": 129,
        "quantity": 2,
        "is_veg": True,
    })
    assert add.status_code == 200
    assert add.json()["subtotal"] == 258

    # Must REJECT order confirmation without explicit_confirmation=True!
    blocked = client.post("/api/mcp/cart/confirm-order?session_id=pytest_s1", json={"explicit_confirmation": False})
    assert blocked.status_code == 400

    # With explicit confirmation in DEMO mode, saves preview without fabricating a live order
    ok = client.post("/api/mcp/cart/confirm-order?session_id=pytest_s1", json={"explicit_confirmation": True})
    assert ok.status_code == 200
    assert ok.json()["is_live"] is False
    assert ok.json()["status"] == "demo_preview_saved"


def test_admin_rbac_and_crud(client):
    student_token = _login(client, "aarav@nmims.edu.in", "Campus@123")
    assert client.get("/api/admin/overview", headers={"Authorization": f"Bearer {student_token}"}).status_code == 403

    admin_token = _login(client, "admin@campusconnect.local", "Admin@123")
    headers = {"Authorization": f"Bearer {admin_token}"}
    ov = client.get("/api/admin/overview", headers=headers)
    assert ov.status_code == 200
    assert ov.json()["restaurants_total"] >= 15
