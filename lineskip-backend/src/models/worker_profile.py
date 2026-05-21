from datetime import datetime, timezone
from src.extensions import db


class WorkerProfile(db.Model):
    __tablename__ = "worker_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    is_online = db.Column(db.Boolean, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    payout_account_id = db.Column(db.String(255), nullable=True)
    background_status = db.Column(db.String(50), default="pending")  # pending | approved | rejected
    current_lat = db.Column(db.Float, nullable=True)
    current_lng = db.Column(db.Float, nullable=True)
    last_location_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "is_online": self.is_online,
            "is_verified": self.is_verified,
            "background_status": self.background_status,
            "current_lat": self.current_lat,
            "current_lng": self.current_lng,
            "last_location_at": (
                self.last_location_at.isoformat() if self.last_location_at else None
            ),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
