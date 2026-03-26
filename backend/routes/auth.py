"""Authentication routes: register, login, and current-user lookup."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

from config.database import db
from models.user import User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")

_REQUIRED_REGISTER_FIELDS = ("username", "email", "password")
_REQUIRED_LOGIN_FIELDS = ("email", "password")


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


@auth_bp.post("/register")
def register():
    """Register a new user account.

    Expects JSON body: username, email, password.
    Returns the created user and a JWT access token.
    """
    body = request.get_json(silent=True)
    if not body:
        return _err("Request body must be JSON.", 400)

    missing = [f for f in _REQUIRED_REGISTER_FIELDS if not body.get(f)]
    if missing:
        return _err(f"Missing required fields: {', '.join(missing)}.", 400)

    username = body["username"].strip()
    email = body["email"].strip().lower()
    password = body["password"]

    if len(username) < 3 or len(username) > 80:
        return _err("Username must be between 3 and 80 characters.", 400)
    if len(password) < 8:
        return _err("Password must be at least 8 characters.", 400)
    if "@" not in email:
        return _err("Invalid email address.", 400)

    try:
        if User.query.filter_by(email=email).first():
            return _err("Email is already registered.", 409)
        if User.query.filter_by(username=username).first():
            return _err("Username is already taken.", 409)

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        token = create_access_token(identity=str(user.id))
        return _ok({"user": user.to_dict(), "access_token": token}, status=201)
    except Exception:
        db.session.rollback()
        return _err("An unexpected error occurred.", 500)


@auth_bp.post("/login")
def login():
    """Authenticate a user and return a JWT access token.

    Expects JSON body: email, password.
    Returns the authenticated user and a JWT access token.
    """
    body = request.get_json(silent=True)
    if not body:
        return _err("Request body must be JSON.", 400)

    missing = [f for f in _REQUIRED_LOGIN_FIELDS if not body.get(f)]
    if missing:
        return _err(f"Missing required fields: {', '.join(missing)}.", 400)

    email = body["email"].strip().lower()
    password = body["password"]

    try:
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            return _err("Invalid email or password.", 401)

        token = create_access_token(identity=str(user.id))
        return _ok({"user": user.to_dict(), "access_token": token})
    except Exception:
        return _err("An unexpected error occurred.", 500)


@auth_bp.get("/me")
@jwt_required()
def me():
    """Return the currently authenticated user's profile.

    Requires a valid JWT in the Authorization header.
    """
    try:
        user_id = int(get_jwt_identity())
        user = db.session.get(User, user_id)
        if not user:
            return _err("User not found.", 404)
        return _ok({"user": user.to_dict()})
    except Exception:
        return _err("An unexpected error occurred.", 500)
