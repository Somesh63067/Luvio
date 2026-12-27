from io import BytesIO
from PIL import Image
import pytest
from werkzeug.security import generate_password_hash
from datetime import date
from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Profile


@pytest.fixture
def app():
    test_app = create_app(TestConfig)
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def _register(client, email, name="Test User", dob="1998-05-10", gender="woman", goal="friendship", role="user"):
    return client.post(
        "/api/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": "Password123!",
            "date_of_birth": dob,
            "gender": gender,
            "connection_preference": goal,
            "role": role,  # Should always be ignored server-side
        },
    )


def _auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def _make_png_bytes():
    buf = BytesIO()
    Image.new("RGB", (64, 64), color=(255, 77, 141)).save(buf, format="PNG")
    buf.seek(0)
    return buf


def test_health_reports_honest_local_mode(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["database_connected"] is True
    assert data["mode"] == "local"
    assert data["features"]["payment_mode"] == "test"
    assert data["features"]["supabase_auth"] is False


def test_registration_enforces_18_plus_and_prevents_role_escalation(client):
    underage = _register(client, "minor@example.com", dob="2015-01-01")
    assert underage.status_code == 400
    assert "18" in underage.get_json()["error"]

    ok = _register(client, "alice@example.com", name="Alice", role="admin")
    assert ok.status_code == 201
    user = ok.get_json()["user"]
    assert user["role"] == "user"  # Cannot escalate to admin via payload

    dup = _register(client, "alice@example.com", name="Alice Dup")
    assert dup.status_code == 409


def test_end_to_end_matching_chat_auth_blocking_and_reporting(client):
    alice_res = _register(client, "alice@test.com", name="Alice", gender="woman", goal="serious_relationship")
    bob_res = _register(client, "bob@test.com", name="Bob", gender="man", goal="serious_relationship")
    eve_res = _register(client, "eve@test.com", name="Eve", gender="woman", goal="friendship")

    alice_tok = alice_res.get_json()["token"]
    bob_tok = bob_res.get_json()["token"]
    eve_tok = eve_res.get_json()["token"]
    alice_id = alice_res.get_json()["user"]["id"]
    bob_id = bob_res.get_json()["user"]["id"]

    # Profile edit + valid image upload + invalid spoofed upload rejection
    upd = client.put(
        "/api/profiles/me",
        headers=_auth_header(alice_tok),
        json={"city": "Bengaluru", "bio": "Love coffee, hikes, and great music.", "onboarding_completed": True},
    )
    assert upd.status_code == 200

    bad_img = client.post(
        "/api/profiles/me/photos",
        headers=_auth_header(alice_tok),
        data={"photo": (BytesIO(b"not-a-real-image"), "evil.png", "image/png")},
        content_type="multipart/form-data",
    )
    assert bad_img.status_code == 400

    good_img = client.post(
        "/api/profiles/me/photos",
        headers=_auth_header(alice_tok),
        data={"photo": (_make_png_bytes(), "avatar.png", "image/png")},
        content_type="multipart/form-data",
    )
    assert good_img.status_code == 201
    assert good_img.get_json()["photo"]["is_primary"] is True

    # Discover
    disc = client.get("/api/discover?city=Bengaluru", headers=_auth_header(bob_tok))
    assert disc.status_code == 200
    assert any(p["id"] == alice_id for p in disc.get_json()["profiles"])

    # Mutual like -> single match & duplicate prevention
    l1 = client.post("/api/likes", headers=_auth_header(alice_tok), json={"target_user_id": bob_id, "action": "like"})
    assert l1.status_code == 200 and l1.get_json()["matched"] is False

    l2 = client.post("/api/likes", headers=_auth_header(bob_tok), json={"target_user_id": alice_id, "action": "like"})
    assert l2.status_code == 200 and l2.get_json()["matched"] is True
    conv_id = l2.get_json()["match"]["conversation_id"]

    # Re-liking does not create duplicate match
    l3 = client.post("/api/likes", headers=_auth_header(bob_tok), json={"target_user_id": alice_id, "action": "like"})
    assert l3.status_code == 200
    matches = client.get("/api/matches", headers=_auth_header(alice_tok)).get_json()["matches"]
    assert len(matches) == 1

    # Private chat authorization: Eve MUST be blocked with 403
    eve_read = client.get(f"/api/conversations/{conv_id}/messages", headers=_auth_header(eve_tok))
    assert eve_read.status_code == 403
    eve_send = client.post(f"/api/conversations/{conv_id}/messages", headers=_auth_header(eve_tok), json={"content": "Snooping"})
    assert eve_send.status_code == 403

    # Alice & Bob can exchange messages + notification generated
    sent = client.post(f"/api/conversations/{conv_id}/messages", headers=_auth_header(alice_tok), json={"content": "Hi Bob!"})
    assert sent.status_code == 201
    msg_id = sent.get_json()["message"]["id"]

    bob_notifs = client.get("/api/notifications", headers=_auth_header(bob_tok)).get_json()
    assert bob_notifs["unread_count"] >= 2  # match + message

    # Report message
    rep = client.post(
        "/api/safety/reports",
        headers=_auth_header(bob_tok),
        json={"target_type": "message", "reported_message_id": msg_id, "reason": "Spam or scam"},
    )
    assert rep.status_code == 201

    # Block user -> disables messaging immediately
    blk = client.post("/api/safety/blocks", headers=_auth_header(alice_tok), json={"user_id": bob_id})
    assert blk.status_code == 201
    after_block = client.post(f"/api/conversations/{conv_id}/messages", headers=_auth_header(bob_tok), json={"content": "Hello?"})
    assert after_block.status_code == 403


def test_admin_rbac_and_suspension_enforcement(app, client):
    user_res = _register(client, "member@test.com", name="Regular Member")
    user_tok = user_res.get_json()["token"]
    user_id = user_res.get_json()["user"]["id"]

    # Regular user denied from admin endpoints
    assert client.get("/api/admin/analytics", headers=_auth_header(user_tok)).status_code == 403

    # Create real admin directly in DB
    with app.app_context():
        admin = Profile(
            email="admin@test.com",
            password_hash=generate_password_hash("AdminPass123!"),
            full_name="Admin User",
            date_of_birth=date(1990, 1, 1),
            gender="other",
            connection_preference="friendship",
            role="admin",
            account_status="active",
            onboarding_completed=True,
        )
        db.session.add(admin)
        db.session.commit()

    admin_login = client.post("/api/auth/login", json={"email": "admin@test.com", "password": "AdminPass123!"})
    admin_tok = admin_login.get_json()["token"]

    analytics = client.get("/api/admin/analytics", headers=_auth_header(admin_tok))
    assert analytics.status_code == 200
    assert analytics.get_json()["analytics"]["total_users"] >= 2

    # Suspend member -> member's token immediately rejected
    susp = client.put(
        f"/api/admin/users/{user_id}/status",
        headers=_auth_header(admin_tok),
        json={"account_status": "suspended", "reason": "Test suspension"},
    )
    assert susp.status_code == 200
    assert client.get("/api/auth/me", headers=_auth_header(user_tok)).status_code == 403


def test_paid_subscription_never_simulates_real_payment(client):
    tok = _register(client, "buyer@test.com").get_json()["token"]
    res = client.post("/api/subscriptions/checkout", headers=_auth_header(tok), json={"plan": "plus"})
    assert res.status_code == 501
    assert res.get_json()["payment_mode"] == "test"
