"""SQLAlchemy database instance shared across the application."""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()


def init_db(app):
    """Initialize the database and migration engine with the Flask app.

    Args:
        app: The Flask application instance.
    """
    db.init_app(app)
    migrate.init_app(app, db)
