"""Shared pytest fixtures for unit and integration tests."""

import sys
import os
import pytest

# Allow imports from backend/ without installing the package.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))


@pytest.fixture()
def app():
    """Create an isolated Flask app backed by an in-memory SQLite database."""
    from app import create_app
    from config.database import db as _db

    flask_app = create_app("testing")

    with flask_app.app_context():
        _db.create_all()
        yield flask_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    """Return a Flask test client for the isolated app."""
    return app.test_client()


@pytest.fixture()
def db(app):
    """Return the SQLAlchemy db instance bound to the active app context."""
    from config.database import db as _db
    return _db


@pytest.fixture()
def registered_user(client):
    """Register a default test user and return their credentials + token."""
    resp = client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123",
    })
    data = resp.get_json()["data"]
    return {
        "id": data["user"]["id"],
        "email": "test@example.com",
        "password": "password123",
        "token": data["access_token"],
        "headers": {"Authorization": f"Bearer {data['access_token']}"},
    }


@pytest.fixture()
def created_trip(client, registered_user):
    """Create a trip for the default test user and return its dict."""
    resp = client.post("/api/v1/trips/", headers=registered_user["headers"], json={
        "title": "Test Trip",
        "description": "A test trip",
        "start_date": "2026-07-01",
        "end_date": "2026-07-10",
    })
    return resp.get_json()["data"]["trip"]
