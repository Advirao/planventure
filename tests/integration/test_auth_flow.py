"""Integration tests for auth endpoints: register, login, and /me."""


def test_register_success(client):
    """Valid registration returns 201 with user data and a JWT token."""
    resp = client.post("/api/v1/auth/register", json={
        "username": "newuser",
        "email": "new@example.com",
        "password": "password123",
    })
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["error"] is None
    assert body["data"]["user"]["username"] == "newuser"
    assert body["data"]["user"]["email"] == "new@example.com"
    assert "password_hash" not in body["data"]["user"]
    assert "access_token" in body["data"]


def test_register_missing_fields(client):
    """Registration with missing fields returns 400."""
    resp = client.post("/api/v1/auth/register", json={"username": "x"})
    assert resp.status_code == 400
    assert resp.get_json()["error"] is not None


def test_register_short_password(client):
    """Registration with a password under 8 characters returns 400."""
    resp = client.post("/api/v1/auth/register", json={
        "username": "user1",
        "email": "u@example.com",
        "password": "short",
    })
    assert resp.status_code == 400


def test_register_short_username(client):
    """Registration with a username under 3 characters returns 400."""
    resp = client.post("/api/v1/auth/register", json={
        "username": "ab",
        "email": "u@example.com",
        "password": "password123",
    })
    assert resp.status_code == 400


def test_register_invalid_email(client):
    """Registration with an email missing '@' returns 400."""
    resp = client.post("/api/v1/auth/register", json={
        "username": "user1",
        "email": "notanemail",
        "password": "password123",
    })
    assert resp.status_code == 400


def test_register_duplicate_email(client):
    """Registering the same email twice returns 409."""
    payload = {"username": "user1", "email": "dup@example.com", "password": "password123"}
    client.post("/api/v1/auth/register", json=payload)

    payload["username"] = "user2"
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


def test_register_duplicate_username(client):
    """Registering the same username twice returns 409."""
    payload = {"username": "dupuser", "email": "a@example.com", "password": "password123"}
    client.post("/api/v1/auth/register", json=payload)

    payload["email"] = "b@example.com"
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


def test_login_success(client, registered_user):
    """Valid credentials return 200 with user data and a JWT token."""
    resp = client.post("/api/v1/auth/login", json={
        "email": registered_user["email"],
        "password": registered_user["password"],
    })
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["error"] is None
    assert "access_token" in body["data"]
    assert body["data"]["user"]["email"] == registered_user["email"]


def test_login_wrong_password(client, registered_user):
    """Wrong password returns 401."""
    resp = client.post("/api/v1/auth/login", json={
        "email": registered_user["email"],
        "password": "wrongpassword",
    })
    assert resp.status_code == 401


def test_login_unknown_email(client):
    """Login with an unregistered email returns 401."""
    resp = client.post("/api/v1/auth/login", json={
        "email": "ghost@example.com",
        "password": "password123",
    })
    assert resp.status_code == 401


def test_login_missing_fields(client):
    """Login without required fields returns 400."""
    resp = client.post("/api/v1/auth/login", json={"email": "a@example.com"})
    assert resp.status_code == 400


def test_me_returns_current_user(client, registered_user):
    """GET /me returns the profile of the authenticated user."""
    resp = client.get("/api/v1/auth/me", headers=registered_user["headers"])
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["data"]["user"]["id"] == registered_user["id"]
    assert body["data"]["user"]["email"] == registered_user["email"]


def test_me_requires_auth(client):
    """GET /me without a JWT returns 401."""
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_me_rejects_bad_token(client):
    """GET /me with an invalid token returns 401 or 422."""
    resp = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer notavalidtoken"})
    assert resp.status_code in (401, 422)
