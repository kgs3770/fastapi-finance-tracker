"""Auth: registration, login, duplicate users and protected routes."""


def test_register_returns_user(client):
    resp = client.post(
        "/auth/register",
        json={"email": "bob@example.com", "password": "password123"},
    )
    assert resp.status_code == 201
    assert resp.json()["email"] == "bob@example.com"
    assert "hashed_password" not in resp.json()


def test_register_duplicate_email_rejected(client, user):
    resp = client.post(
        "/auth/register",
        json={"email": "alice@example.com", "password": "password123"},
    )
    assert resp.status_code == 400


def test_register_short_password_rejected(client):
    resp = client.post("/auth/register", json={"email": "x@example.com", "password": "short"})
    assert resp.status_code == 422


def test_login_returns_jwt(client, user):
    resp = client.post(
        "/auth/login",
        data={"username": "alice@example.com", "password": "password123"},
    )
    assert resp.status_code == 200
    assert resp.json()["token_type"] == "bearer"
    assert resp.json()["access_token"]


def test_login_wrong_password_rejected(client, user):
    resp = client.post(
        "/auth/login",
        data={"username": "alice@example.com", "password": "wrongpassword"},
    )
    assert resp.status_code == 401


def test_protected_route_requires_auth(client):
    resp = client.get("/transactions")
    assert resp.status_code == 401
