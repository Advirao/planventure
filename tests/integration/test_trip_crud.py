"""Integration tests for all 5 trip CRUD endpoints."""


def test_create_trip_success(client, registered_user):
    """Valid trip creation returns 201 with the new trip."""
    resp = client.post("/api/v1/trips/", headers=registered_user["headers"], json={
        "title": "Japan Adventure",
        "description": "Cherry blossoms",
        "start_date": "2026-04-01",
        "end_date": "2026-04-14",
    })
    assert resp.status_code == 201
    trip = resp.get_json()["data"]["trip"]
    assert trip["title"] == "Japan Adventure"
    assert trip["start_date"] == "2026-04-01"
    assert trip["end_date"] == "2026-04-14"
    assert trip["user_id"] == registered_user["id"]


def test_create_trip_minimal(client, registered_user):
    """Trip can be created with title only."""
    resp = client.post("/api/v1/trips/", headers=registered_user["headers"], json={
        "title": "Quick Trip",
    })
    assert resp.status_code == 201
    trip = resp.get_json()["data"]["trip"]
    assert trip["start_date"] is None
    assert trip["end_date"] is None


def test_create_trip_missing_title(client, registered_user):
    """Trip creation without a title returns 400."""
    resp = client.post("/api/v1/trips/", headers=registered_user["headers"], json={
        "description": "No title here",
    })
    assert resp.status_code == 400


def test_create_trip_end_before_start(client, registered_user):
    """Trip with end_date before start_date returns 400."""
    resp = client.post("/api/v1/trips/", headers=registered_user["headers"], json={
        "title": "Bad Dates",
        "start_date": "2026-06-10",
        "end_date": "2026-06-01",
    })
    assert resp.status_code == 400


def test_create_trip_invalid_date_format(client, registered_user):
    """Trip with a non-ISO date string returns 400."""
    resp = client.post("/api/v1/trips/", headers=registered_user["headers"], json={
        "title": "Bad Format",
        "start_date": "June 1st 2026",
    })
    assert resp.status_code == 400


def test_create_trip_requires_auth(client):
    """Trip creation without a JWT returns 401."""
    resp = client.post("/api/v1/trips/", json={"title": "Unauthorized"})
    assert resp.status_code == 401


def test_list_trips(client, registered_user):
    """GET /trips returns all trips belonging to the current user."""
    client.post("/api/v1/trips/", headers=registered_user["headers"], json={"title": "Trip A"})
    client.post("/api/v1/trips/", headers=registered_user["headers"], json={"title": "Trip B"})

    resp = client.get("/api/v1/trips/", headers=registered_user["headers"])
    assert resp.status_code == 200
    body = resp.get_json()["data"]
    assert body["total"] == 2
    titles = [t["title"] for t in body["trips"]]
    assert "Trip A" in titles
    assert "Trip B" in titles


def test_list_trips_only_own(client, registered_user):
    """Users can only see their own trips."""
    client.post("/api/v1/trips/", headers=registered_user["headers"], json={"title": "My Trip"})

    other = client.post("/api/v1/auth/register", json={
        "username": "other", "email": "other@example.com", "password": "password123"
    })
    other_token = other.get_json()["data"]["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}
    client.post("/api/v1/trips/", headers=other_headers, json={"title": "Their Trip"})

    resp = client.get("/api/v1/trips/", headers=registered_user["headers"])
    trips = resp.get_json()["data"]["trips"]
    assert all(t["user_id"] == registered_user["id"] for t in trips)
    assert len(trips) == 1


def test_list_trips_pagination(client, registered_user):
    """Pagination parameters limit the number of trips returned."""
    for i in range(5):
        client.post("/api/v1/trips/", headers=registered_user["headers"], json={"title": f"Trip {i}"})

    resp = client.get("/api/v1/trips/?page=1&per_page=2", headers=registered_user["headers"])
    body = resp.get_json()["data"]
    assert len(body["trips"]) == 2
    assert body["total"] == 5


def test_get_trip(client, registered_user, created_trip):
    """GET /trips/<id> returns the trip with its destinations list."""
    trip_id = created_trip["id"]
    resp = client.get(f"/api/v1/trips/{trip_id}", headers=registered_user["headers"])
    assert resp.status_code == 200
    trip = resp.get_json()["data"]["trip"]
    assert trip["id"] == trip_id
    assert "destinations" in trip


def test_get_trip_not_found(client, registered_user):
    """GET /trips/<id> for a non-existent trip returns 404."""
    resp = client.get("/api/v1/trips/99999", headers=registered_user["headers"])
    assert resp.status_code == 404


def test_get_trip_other_user_returns_404(client, registered_user, created_trip):
    """A user cannot access another user's trip — gets 404, not 403."""
    other = client.post("/api/v1/auth/register", json={
        "username": "other", "email": "other@example.com", "password": "password123"
    })
    other_headers = {"Authorization": f"Bearer {other.get_json()['data']['access_token']}"}

    resp = client.get(f"/api/v1/trips/{created_trip['id']}", headers=other_headers)
    assert resp.status_code == 404


def test_update_trip(client, registered_user, created_trip):
    """PUT /trips/<id> updates the provided fields."""
    trip_id = created_trip["id"]
    resp = client.put(f"/api/v1/trips/{trip_id}", headers=registered_user["headers"], json={
        "title": "Updated Title",
        "end_date": "2026-07-20",
    })
    assert resp.status_code == 200
    trip = resp.get_json()["data"]["trip"]
    assert trip["title"] == "Updated Title"
    assert trip["end_date"] == "2026-07-20"
    assert trip["start_date"] == created_trip["start_date"]  # unchanged


def test_update_trip_empty_title(client, registered_user, created_trip):
    """PUT with an empty title returns 400."""
    resp = client.put(f"/api/v1/trips/{created_trip['id']}", headers=registered_user["headers"], json={
        "title": "   ",
    })
    assert resp.status_code == 400


def test_update_trip_not_found(client, registered_user):
    """PUT on a non-existent trip returns 404."""
    resp = client.put("/api/v1/trips/99999", headers=registered_user["headers"], json={
        "title": "Ghost",
    })
    assert resp.status_code == 404


def test_delete_trip(client, registered_user, created_trip):
    """DELETE /trips/<id> removes the trip and returns the deleted ID."""
    trip_id = created_trip["id"]
    resp = client.delete(f"/api/v1/trips/{trip_id}", headers=registered_user["headers"])
    assert resp.status_code == 200
    assert resp.get_json()["data"]["deleted_id"] == trip_id

    get_resp = client.get(f"/api/v1/trips/{trip_id}", headers=registered_user["headers"])
    assert get_resp.status_code == 404


def test_delete_trip_not_found(client, registered_user):
    """DELETE on a non-existent trip returns 404."""
    resp = client.delete("/api/v1/trips/99999", headers=registered_user["headers"])
    assert resp.status_code == 404


def test_delete_trip_requires_auth(client, created_trip):
    """DELETE without a JWT returns 401."""
    resp = client.delete(f"/api/v1/trips/{created_trip['id']}")
    assert resp.status_code == 401
