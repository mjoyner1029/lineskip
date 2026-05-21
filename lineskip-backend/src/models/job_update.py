from datetime import datetime, timezone
from src.extensions import db


class UpdateType:
    CHECKIN = "checkin"
    PROGRESS = "progress"
    PHOTO = "photo"
    LOCATION = "location"
    STATUS = "status"
    NOTE = "note"

    ALL = [CHECKIN, PROGRESS, PHOTO, LOCATION, STATUS, NOTE]


class JobUpdate(db.Model):
    __tablename__ = "job_updates"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    update_type = db.Column(db.String(30), nullable=False)
    note = db.Column(db.Text, nullable=True)
    photo_url = db.Column(db.String(500), nullable=True)
    lat = db.Column(db.Float, nullable=True)
    lng = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    # Relationship
    user = db.relationship("User", backref="job_updates", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "user_id": self.user_id,
            "update_type": self.update_type,
            "note": self.note,
            "photo_url": self.photo_url,
            "lat": self.lat,
            "lng": self.lng,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
