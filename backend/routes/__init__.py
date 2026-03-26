"""Blueprint registration for all API route modules."""

from .auth import auth_bp
from .trips import trips_bp
from .destinations import destinations_bp


def register_blueprints(app):
    """Register all route blueprints with the Flask application.

    Args:
        app: The Flask application instance.
    """
    app.register_blueprint(auth_bp)
    app.register_blueprint(trips_bp)
    app.register_blueprint(destinations_bp)
