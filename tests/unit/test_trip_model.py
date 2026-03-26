"""Unit tests for the Trip model."""

from datetime import date
from models.user import User
from models.trip import Trip
from models.destination import Destination


def _make_user(db, username="tripper", email="tripper@example.com"):
    """Create and persist a minimal User for trip ownership tests."""
    user = User(username=username, email=email)
    user.set_password("pw")
    db.session.add(user)
    db.session.commit()
    return user


def test_create_trip(db):
    """Trip can be created with required fields and persisted."""
    user = _make_user(db)
    trip = Trip(
        title="Paris Getaway",
        description="Romantic trip",
        start_date=date(2026, 8, 1),
        end_date=date(2026, 8, 10),
        user_id=user.id,
    )
    db.session.add(trip)
    db.session.commit()

    fetched = db.session.get(Trip, trip.id)
    assert fetched is not None
    assert fetched.title == "Paris Getaway"
    assert fetched.user_id == user.id
    assert fetched.created_at is not None


def test_trip_optional_fields(db):
    """Trip can be created without description and dates."""
    user = _make_user(db)
    trip = Trip(title="Minimal Trip", user_id=user.id)
    db.session.add(trip)
    db.session.commit()

    assert trip.description is None
    assert trip.start_date is None
    assert trip.end_date is None


def test_trip_to_dict(db):
    """to_dict returns all expected fields with ISO-formatted dates."""
    user = _make_user(db)
    trip = Trip(
        title="Tokyo Tour",
        start_date=date(2026, 9, 1),
        end_date=date(2026, 9, 14),
        user_id=user.id,
    )
    db.session.add(trip)
    db.session.commit()

    result = trip.to_dict()
    assert result["title"] == "Tokyo Tour"
    assert result["start_date"] == "2026-09-01"
    assert result["end_date"] == "2026-09-14"
    assert result["user_id"] == user.id
    assert "id" in result
    assert "created_at" in result


def test_trip_user_relationship(db):
    """Trip.user back-reference resolves to the owning User."""
    user = _make_user(db)
    trip = Trip(title="Linked Trip", user_id=user.id)
    db.session.add(trip)
    db.session.commit()

    assert trip.user.id == user.id
    assert trip.user.username == "tripper"


def test_trip_destination_cascade_delete(db):
    """Deleting a trip removes all its destinations."""
    user = _make_user(db)
    trip = Trip(title="Cascade Test", user_id=user.id)
    db.session.add(trip)
    db.session.commit()

    dest = Destination(name="Rome", country="Italy", trip_id=trip.id, order_position=0)
    db.session.add(dest)
    db.session.commit()
    dest_id = dest.id

    db.session.delete(trip)
    db.session.commit()

    assert db.session.get(Destination, dest_id) is None
