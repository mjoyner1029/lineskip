from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from src.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")  # customer | worker | both
    profile_photo_url = db.Column(db.String(500), nullable=True)
    rating_avg = db.Column(db.Float, default=0.0)
    rating_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    worker_profile = db.relationship("WorkerProfile", backref="user", uselist=False, lazy=True)
    customer_jobs = db.relationship(
        "Job", foreign_keys="Job.customer_id", backref="customer", lazy=True
    )
    worker_jobs = db.relationship("Job", foreign_keys="Job.worker_id", backref="worker", lazy=True)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "role": self.role,
            "profile_photo_url": self.profile_photo_url,
            "rating_avg": self.rating_avg,
            "rating_count": self.rating_count,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def to_public_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "profile_photo_url": self.profile_photo_url,
            "rating_avg": self.rating_avg,
            "rating_count": self.rating_count,
        }
