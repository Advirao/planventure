"""Destination routes: CRUD for destinations within a trip."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from config.database import db
from models.trip import Trip
from models.destination import Destination

destinations_bp = Blueprint("destinations", __name__, url_prefix="/api/v1/trips")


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


def _current_user_id():
    """Return the integer user ID from the current JWT identity.

    Returns:
        Integer user ID.
    """
    return int(get_jwt_identity())


def _owned_trip(trip_id, user_id):
    """Fetch a trip owned by the given user, or return None.

    Args:
        trip_id: Primary key of the trip.
        user_id: ID of the authenticated user.

    Returns:
        A Trip instance or None.
    """
    return Trip.query.filter_by(id=trip_id, user_id=user_id).first()


def _next_position(trip_id):
    """Return the next available order_position for a trip's destinations.

    Args:
        trip_id: Primary key of the trip.

    Returns:
        Integer one higher than the current maximum position, or 0 if empty.
    """
    last = (
        Destination.query.filter_by(trip_id=trip_id)
        .order_by(Destination.order_position.desc())
        .first()
    )
    return (last.order_position + 1) if last else 0


@destinations_bp.get("/<int:trip_id>/destinations")
@jwt_required()
def list_destinations(trip_id):
    """Return all destinations for a trip ordered by position.

    Args:
        trip_id: Primary key of the parent trip.
    """
    try:
        if not _owned_trip(trip_id, _current_user_id()):
            return _err("Trip not found.", 404)

        destinations = (
            Destination.query.filter_by(trip_id=trip_id)
            .order_by(Destination.order_position)
            .all()
        )
        return _ok({"destinations": [d.to_dict() for d in destinations]})
    except Exception:
        return _err("An unexpected error occurred.", 500)


@destinations_bp.post("/<int:trip_id>/destinations")
@jwt_required()
def add_destination(trip_id):
    """Add a destination to a trip.

    Args:
        trip_id: Primary key of the parent trip.
    Expects JSON body: name (required), country (required), notes, order_position.
    """
    body = request.get_json(silent=True)
    if not body:
        return _err("Request body must be JSON.", 400)

    name = (body.get("name") or "").strip()
    country = (body.get("country") or "").strip()

    if not name:
        return _err("Field 'name' is required.", 400)
    if len(name) > 200:
        return _err("Name must be 200 characters or fewer.", 400)
    if not country:
        return _err("Field 'country' is required.", 400)
    if len(country) > 100:
        return _err("Country must be 100 characters or fewer.", 400)

    try:
        if not _owned_trip(trip_id, _current_user_id()):
            return _err("Trip not found.", 404)

        if "order_position" in body:
            position = body["order_position"]
            if not isinstance(position, int) or position < 0:
                return _err("'order_position' must be a non-negative integer.", 400)
        else:
            position = _next_position(trip_id)

        destination = Destination(
            name=name,
            country=country,
            notes=(body.get("notes") or "").strip() or None,
            trip_id=trip_id,
            order_position=position,
        )
        db.session.add(destination)
        db.session.commit()
        return _ok({"destination": destination.to_dict()}, status=201)
    except Exception:
        db.session.rollback()
        return _err("An unexpected error occurred.", 500)


@destinations_bp.put("/<int:trip_id>/destinations/<int:dest_id>")
@jwt_required()
def update_destination(trip_id, dest_id):
    """Update a destination within a trip.

    Args:
        trip_id: Primary key of the parent trip.
        dest_id: Primary key of the destination.
    Accepts JSON body with any of: name, country, notes, order_position.
    """
    body = request.get_json(silent=True)
    if not body:
        return _err("Request body must be JSON.", 400)

    try:
        if not _owned_trip(trip_id, _current_user_id()):
            return _err("Trip not found.", 404)

        dest = Destination.query.filter_by(id=dest_id, trip_id=trip_id).first()
        if not dest:
            return _err("Destination not found.", 404)

        if "name" in body:
            name = (body["name"] or "").strip()
            if not name:
                return _err("Field 'name' cannot be empty.", 400)
            if len(name) > 200:
                return _err("Name must be 200 characters or fewer.", 400)
            dest.name = name

        if "country" in body:
            country = (body["country"] or "").strip()
            if not country:
                return _err("Field 'country' cannot be empty.", 400)
            if len(country) > 100:
                return _err("Country must be 100 characters or fewer.", 400)
            dest.country = country

        if "notes" in body:
            dest.notes = (body["notes"] or "").strip() or None

        if "order_position" in body:
            position = body["order_position"]
            if not isinstance(position, int) or position < 0:
                return _err("'order_position' must be a non-negative integer.", 400)
            dest.order_position = position

        db.session.commit()
        return _ok({"destination": dest.to_dict()})
    except Exception:
        db.session.rollback()
        return _err("An unexpected error occurred.", 500)


@destinations_bp.delete("/<int:trip_id>/destinations/<int:dest_id>")
@jwt_required()
def delete_destination(trip_id, dest_id):
    """Delete a destination from a trip.

    Args:
        trip_id: Primary key of the parent trip.
        dest_id: Primary key of the destination.
    """
    try:
        if not _owned_trip(trip_id, _current_user_id()):
            return _err("Trip not found.", 404)

        dest = Destination.query.filter_by(id=dest_id, trip_id=trip_id).first()
        if not dest:
            return _err("Destination not found.", 404)

        db.session.delete(dest)
        db.session.commit()
        return _ok({"deleted_id": dest_id})
    except Exception:
        db.session.rollback()
        return _err("An unexpected error occurred.", 500)
