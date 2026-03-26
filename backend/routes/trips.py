"""Trip routes: CRUD operations for a user's trips."""

from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from config.database import db
from models.trip import Trip
from models.destination import Destination

trips_bp = Blueprint("trips", __name__, url_prefix="/api/v1/trips")


def _ok(data, message="success", status=200):
    """Build a standard success envelope.

    Args:
        data: The payload to include under the 'data' key.
        message: Human-readable status message.
        status: HTTP status code.

    Returns:
        A Flask JSON response.
    """
    return jsonify({"data": data, "error": None, "message": message}), status


def _err(message, status):
    """Build a standard error envelope.

    Args:
        message: Human-readable error description.
        status: HTTP status code.

    Returns:
        A Flask JSON response.
    """
    return jsonify({"data": None, "error": message, "message": "error"}), status


def _parse_date(value, field_name):
    """Parse an ISO date string (YYYY-MM-DD) or return None.

    Args:
        value: The raw string value from the request body.
        field_name: Name used in the error message if parsing fails.

    Returns:
        A date object, or None if value is falsy.

    Raises:
        ValueError: If the string is present but not a valid ISO date.
    """
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"'{field_name}' must be a valid date in YYYY-MM-DD format.")


def _current_user_id():
    """Return the integer user ID from the current JWT identity.

    Returns:
        Integer user ID.
    """
    return int(get_jwt_identity())


def _owned_trip(trip_id, user_id):
    """Fetch a trip that belongs to the given user, or return None.

    Args:
        trip_id: Primary key of the trip.
        user_id: ID of the authenticated user.

    Returns:
        A Trip instance or None.
    """
    return Trip.query.filter_by(id=trip_id, user_id=user_id).first()


@trips_bp.get("/")
@jwt_required()
def list_trips():
    """Return a paginated list of the current user's trips."""
    try:
        page = max(1, request.args.get("page", 1, type=int))
        per_page = min(100, max(1, request.args.get("per_page", 20, type=int)))
        user_id = _current_user_id()

        pagination = (
            Trip.query.filter_by(user_id=user_id)
            .order_by(Trip.created_at.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )
        return _ok({
            "trips": [t.to_dict() for t in pagination.items],
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
        })
    except Exception:
        return _err("An unexpected error occurred.", 500)


@trips_bp.post("/")
@jwt_required()
def create_trip():
    """Create a new trip for the current user.

    Expects JSON body: title (required), description, start_date, end_date.
    """
    body = request.get_json(silent=True)
    if not body:
        return _err("Request body must be JSON.", 400)

    title = (body.get("title") or "").strip()
    if not title:
        return _err("Field 'title' is required.", 400)
    if len(title) > 200:
        return _err("Title must be 200 characters or fewer.", 400)

    try:
        start_date = _parse_date(body.get("start_date"), "start_date")
        end_date = _parse_date(body.get("end_date"), "end_date")
    except ValueError as exc:
        return _err(str(exc), 400)

    if start_date and end_date and end_date < start_date:
        return _err("'end_date' cannot be before 'start_date'.", 400)

    try:
        trip = Trip(
            title=title,
            description=(body.get("description") or "").strip() or None,
            start_date=start_date,
            end_date=end_date,
            user_id=_current_user_id(),
        )
        db.session.add(trip)
        db.session.commit()
        return _ok({"trip": trip.to_dict()}, status=201)
    except Exception:
        db.session.rollback()
        return _err("An unexpected error occurred.", 500)


@trips_bp.get("/<int:trip_id>")
@jwt_required()
def get_trip(trip_id):
    """Return a single trip including its ordered list of destinations.

    Args:
        trip_id: Primary key of the trip.
    """
    try:
        trip = _owned_trip(trip_id, _current_user_id())
        if not trip:
            return _err("Trip not found.", 404)

        destinations = (
            Destination.query.filter_by(trip_id=trip_id)
            .order_by(Destination.order_position)
            .all()
        )
        data = trip.to_dict()
        data["destinations"] = [d.to_dict() for d in destinations]
        return _ok({"trip": data})
    except Exception:
        return _err("An unexpected error occurred.", 500)


@trips_bp.put("/<int:trip_id>")
@jwt_required()
def update_trip(trip_id):
    """Update fields of an existing trip.

    Args:
        trip_id: Primary key of the trip.
    Accepts JSON body with any of: title, description, start_date, end_date.
    """
    body = request.get_json(silent=True)
    if not body:
        return _err("Request body must be JSON.", 400)

    try:
        trip = _owned_trip(trip_id, _current_user_id())
        if not trip:
            return _err("Trip not found.", 404)

        if "title" in body:
            title = (body["title"] or "").strip()
            if not title:
                return _err("Field 'title' cannot be empty.", 400)
            if len(title) > 200:
                return _err("Title must be 200 characters or fewer.", 400)
            trip.title = title

        if "description" in body:
            trip.description = (body["description"] or "").strip() or None

        if "start_date" in body:
            trip.start_date = _parse_date(body["start_date"], "start_date")

        if "end_date" in body:
            trip.end_date = _parse_date(body["end_date"], "end_date")

        if trip.start_date and trip.end_date and trip.end_date < trip.start_date:
            return _err("'end_date' cannot be before 'start_date'.", 400)

        db.session.commit()
        return _ok({"trip": trip.to_dict()})
    except ValueError as exc:
        return _err(str(exc), 400)
    except Exception:
        db.session.rollback()
        return _err("An unexpected error occurred.", 500)


@trips_bp.delete("/<int:trip_id>")
@jwt_required()
def delete_trip(trip_id):
    """Delete a trip and all its destinations.

    Args:
        trip_id: Primary key of the trip.
    """
    try:
        trip = _owned_trip(trip_id, _current_user_id())
        if not trip:
            return _err("Trip not found.", 404)

        db.session.delete(trip)
        db.session.commit()
        return _ok({"deleted_id": trip_id})
    except Exception:
        db.session.rollback()
        return _err("An unexpected error occurred.", 500)
