from datetime import datetime, timezone
from src.extensions import db


class PaymentStatus:
    PENDING = "pending"
    AUTHORIZED = "authorized"
    CAPTURED = "captured"
    REFUNDED = "refunded"
    FAILED = "failed"

    ALL = [PENDING, AUTHORIZED, CAPTURED, REFUNDED, FAILED]


class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    worker_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)

    stripe_payment_intent_id = db.Column(db.String(255), nullable=True, unique=True)

    subtotal_cents = db.Column(db.Integer, nullable=False)
    platform_fee_cents = db.Column(db.Integer, nullable=False, default=0)
    tip_cents = db.Column(db.Integer, nullable=False, default=0)
    total_cents = db.Column(db.Integer, nullable=False)

    status = db.Column(db.String(30), nullable=False, default=PaymentStatus.PENDING)

    authorized_at = db.Column(db.DateTime, nullable=True)
    captured_at = db.Column(db.DateTime, nullable=True)
    refunded_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "customer_id": self.customer_id,
            "worker_id": self.worker_id,
            "stripe_payment_intent_id": self.stripe_payment_intent_id,
            "subtotal_cents": self.subtotal_cents,
            "platform_fee_cents": self.platform_fee_cents,
            "tip_cents": self.tip_cents,
            "total_cents": self.total_cents,
            "status": self.status,
            "authorized_at": (self.authorized_at.isoformat() if self.authorized_at else None),
            "captured_at": (self.captured_at.isoformat() if self.captured_at else None),
            "refunded_at": (self.refunded_at.isoformat() if self.refunded_at else None),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
