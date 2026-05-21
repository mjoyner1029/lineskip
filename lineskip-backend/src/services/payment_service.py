from datetime import datetime, timezone
from src.extensions import db
from src.models.payment import Payment, PaymentStatus


class PaymentService:
    """
    Payment service using Stripe for authorization and capture.

    MVP flow:
    1. Customer creates job → create payment intent (authorize only)
    2. Job completes → capture the payment
    3. Cancellation → refund/void the authorization

    For MVP, Stripe calls are stubbed with mock intent IDs.
    Replace with real stripe.PaymentIntent calls when ready.
    """

    @staticmethod
    def authorize_job_payment(job):
        """Create a payment hold when job is posted."""
        # In production, call stripe.PaymentIntent.create with capture_method='manual'
        mock_intent_id = f"pi_mock_{job.id}_{int(datetime.now(timezone.utc).timestamp())}"

        payment = Payment(
            job_id=job.id,
            customer_id=job.customer_id,
            subtotal_cents=job.worker_payout_cents,
            platform_fee_cents=job.platform_fee_cents,
            total_cents=job.total_amount_cents,
            stripe_payment_intent_id=mock_intent_id,
            status=PaymentStatus.AUTHORIZED,
            authorized_at=datetime.now(timezone.utc),
        )
        db.session.add(payment)
        db.session.commit()

        return payment, None

    @staticmethod
    def capture_job_payment(job_id: int):
        """Capture payment after job completion."""
        payment = Payment.query.filter_by(job_id=job_id).first()
        if not payment:
            return None, "Payment not found"

        if payment.status != PaymentStatus.AUTHORIZED:
            return None, "Payment is not in authorized state"

        # In production, call stripe.PaymentIntent.capture
        payment.status = PaymentStatus.CAPTURED
        payment.captured_at = datetime.now(timezone.utc)
        db.session.commit()

        return payment, None

    @staticmethod
    def refund_payment(job_id: int):
        """Refund/void payment on cancellation."""
        payment = Payment.query.filter_by(job_id=job_id).first()
        if not payment:
            return None, "Payment not found"

        if payment.status not in (PaymentStatus.AUTHORIZED, PaymentStatus.CAPTURED):
            return None, "Payment cannot be refunded"

        # In production, call stripe.Refund.create
        payment.status = PaymentStatus.REFUNDED
        payment.refunded_at = datetime.now(timezone.utc)
        db.session.commit()

        return payment, None

    @staticmethod
    def add_tip(job_id: int, tip_cents: int):
        """Add a tip after job completion."""
        payment = Payment.query.filter_by(job_id=job_id).first()
        if not payment:
            return None, "Payment not found"

        if payment.status != PaymentStatus.CAPTURED:
            return None, "Payment must be captured before adding tip"

        if tip_cents < 0:
            return None, "Tip cannot be negative"

        payment.tip_cents = tip_cents
        payment.total_cents = payment.subtotal_cents + payment.platform_fee_cents + tip_cents
        db.session.commit()

        # In production, create a separate charge for the tip
        return payment, None

    @staticmethod
    def get_payment_history(user_id: int, role: str):
        if role == "customer":
            payments = (
                Payment.query.filter_by(customer_id=user_id)
                .order_by(Payment.created_at.desc())
                .all()
            )
        else:
            payments = (
                Payment.query.filter_by(worker_id=user_id).order_by(Payment.created_at.desc()).all()
            )
        return payments
