"""Destination model representing a stop within a trip."""

from config.database import db


class Destination(db.Model):
    """A destination (stop) within a trip, ordered by position."""

    __tablename__ = "destinations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trips.id"), nullable=False)
    order_position = db.Column(db.Integer, nullable=False, default=0)

    trip = db.relationship("Trip", back_populates="destinations")

    def to_dict(self):
        """Serialize the destination to a dictionary.

        Returns:
            A dict with id, name, country, notes, trip_id,
            and order_position fields.
        """
        return {
            "id": self.id,
            "name": self.name,
            "country": self.country,
            "notes": self.notes,
            "trip_id": self.trip_id,
            "order_position": self.order_position,
        }
