"""Flask application factory for Planventure."""

import os
from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS

from config.settings import config_by_name
from config.database import init_db


def create_app(config_name=None):
    """Create and configure the Flask application.

    Args:
        config_name: One of 'development' or 'production'. Defaults to
            the FLASK_ENV environment variable, falling back to 'development'.

    Returns:
        A configured Flask application instance.
    """
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    CORS(app)
    JWTManager(app)
    init_db(app)

    _register_models()
    _register_blueprints(app)

    @app.get("/api/v1/health")
    def health_check():
        """Return a simple health-check response."""
        return {"data": {"status": "ok"}, "error": None, "message": "success"}

    return app


def _register_models():
    """Import all models so SQLAlchemy registers their metadata."""
    from models import user, trip, destination  # noqa: F401


def _register_blueprints(app):
    """Attach all API blueprints to the application.

    Args:
        app: The Flask application instance.
    """
    from routes import register_blueprints
    register_blueprints(app)


if __name__ == "__main__":
    app = create_app()
    app.run()
