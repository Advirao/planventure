"""User model representing an authenticated account."""

from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from config.database import db


class User(db.Model):
    """A registered user of Planventure."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    trips = db.relationship("Trip", back_populates="user", lazy="dynamic")

    def set_password(self, password):
        """Hash and store a plain-text password.

        Args:
            password: The plain-text password to hash.
        """
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify a plain-text password against the stored hash.

        Args:
            password: The plain-text password to verify.

        Returns:
            True if the password matches, False otherwise.
        """
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Serialize the user to a dictionary (excludes password hash).

        Returns:
            A dict with id, username, email, and created_at fields.
        """
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
        }
