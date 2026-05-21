from datetime import datetime, timezone
from src.extensions import db


class JobStatus:
    OPEN = "open"
    ACCEPTED = "accepted"
    EN_ROUTE = "en_route"
    CHECKED_IN = "checked_in"
    IN_LINE = "in_line"
    HANDOFF_READY = "handoff_ready"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DISPUTED = "disputed"

    ALL = [
        OPEN,
        ACCEPTED,
        EN_ROUTE,
        CHECKED_IN,
        IN_LINE,
        HANDOFF_READY,
        COMPLETED,
        CANCELLED,
        DISPUTED,
    ]
    ACTIVE = [OPEN, ACCEPTED, EN_ROUTE, CHECKED_IN, IN_LINE, HANDOFF_READY]


class LineType:
    DMV = "dmv"
    RESTAURANT = "restaurant"
    EVENT = "event"
    RETAIL = "retail"
    OTHER = "other"

    ALL = [DMV, RESTAURANT, EVENT, RETAIL, OTHER]


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    worker_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)

    title = db.Column(db.String(255), nullable=True)
    line_type = db.Column(db.String(50), nullable=False, default=LineType.OTHER)
    place_name = db.Column(db.String(255), nullable=False)
    address = db.Column(db.String(500), nullable=False)
    lat = db.Column(db.Float, nullable=False)
    lng = db.Column(db.Float, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    estimated_wait_minutes = db.Column(db.Integer, nullable=True)
    customer_arrival_eta_minutes = db.Column(db.Integer, nullable=True)

    worker_payout_cents = db.Column(db.Integer, nullable=False)
    platform_fee_cents = db.Column(db.Integer, nullable=False, default=0)
    total_amount_cents = db.Column(db.Integer, nullable=False, default=0)
    time_of_day_label = db.Column(db.String(50), nullable=True)
    is_priority = db.Column(db.Boolean, nullable=False, default=False)
    distance_bonus_cents = db.Column(db.Integer, nullable=False, default=0)

    status = db.Column(db.String(30), nullable=False, default=JobStatus.OPEN, index=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    accepted_at = db.Column(db.DateTime, nullable=True)
    checked_in_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    cancelled_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    updates = db.relationship(
        "JobUpdate", backref="job", lazy=True, order_by="JobUpdate.created_at.desc()"
    )
    payment = db.relationship("Payment", backref="job", uselist=False, lazy=True)
    ratings = db.relationship("Rating", backref="job", lazy=True)

    def to_dict(self, include_worker=False, include_customer=False):
        data = {
            "id": self.id,
            "customer_id": self.customer_id,
            "worker_id": self.worker_id,
            "title": self.title,
            "line_type": self.line_type,
            "place_name": self.place_name,
            "address": self.address,
            "lat": self.lat,
            "lng": self.lng,
            "notes": self.notes,
            "estimated_wait_minutes": self.estimated_wait_minutes,
            "customer_arrival_eta_minutes": self.customer_arrival_eta_minutes,
            "worker_payout_cents": self.worker_payout_cents,
            "platform_fee_cents": self.platform_fee_cents,
            "total_amount_cents": self.total_amount_cents,
            "time_of_day_label": self.time_of_day_label,
            "is_priority": self.is_priority,
            "distance_bonus_cents": self.distance_bonus_cents,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "accepted_at": self.accepted_at.isoformat() if self.accepted_at else None,
            "checked_in_at": (self.checked_in_at.isoformat() if self.checked_in_at else None),
            "completed_at": (self.completed_at.isoformat() if self.completed_at else None),
            "cancelled_at": (self.cancelled_at.isoformat() if self.cancelled_at else None),
        }
        if include_worker and self.worker:
            data["worker"] = self.worker.to_public_dict()
        if include_customer and self.customer:
            data["customer"] = self.customer.to_public_dict()
        return data

    def to_feed_dict(self):
        """Lightweight dict for job feed cards."""
        return {
            "id": self.id,
            "place_name": self.place_name,
            "address": self.address,
            "lat": self.lat,
            "lng": self.lng,
            "line_type": self.line_type,
            "notes": self.notes,
            "estimated_wait_minutes": self.estimated_wait_minutes,
            "worker_payout_cents": self.worker_payout_cents,
            "is_priority": self.is_priority,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
