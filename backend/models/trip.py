"""Trip model representing a travel plan owned by a user."""

from datetime import datetime, timezone
from config.database import db


class Trip(db.Model):
    """A travel trip belonging to a user."""

    __tablename__ = "trips"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    user = db.relationship("User", back_populates="trips")
    destinations = db.relationship(
        "Destination", back_populates="trip", lazy="dynamic", cascade="all, delete-orphan"
    )

    def to_dict(self):
        """Serialize the trip to a dictionary.

        Returns:
            A dict with id, title, description, start_date, end_date,
            user_id, and created_at fields.
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
        }
