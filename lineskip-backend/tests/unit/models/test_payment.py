"""Unit tests for Payment model."""

import pytest
from datetime import datetime
from src.models.payment import Payment
from tests.factories import PaymentFactory, CompletedJobFactory


@pytest.mark.unit
class TestPaymentModel:
    """Test suite for Payment model."""

    def test_create_payment(self, db, open_job):
        """Test creating a payment."""
        payment = Payment(
            job_id=open_job.id,
            customer_id=open_job.customer_id,
            subtotal_cents=2500,
            platform_fee_cents=500,
            tip_cents=0,
            total_cents=3000,
            status="authorized",
            stripe_payment_intent_id="pi_test_123",
        )
        db.session.add(payment)
        db.session.commit()
        
        assert payment.id is not None
        assert payment.job_id == open_job.id
        assert payment.subtotal_cents == 2500
        assert payment.total_cents == 3000
        assert payment.status == "authorized"

    def test_payment_factory(self, db):
        """Test creating payment with factory."""
        payment = PaymentFactory()
        
        assert payment.id is not None
        assert payment.job_id is not None
        assert payment.subtotal_cents > 0
        assert payment.total_cents > 0

    def test_payment_statuses(self, db):
        """Test different payment statuses."""
        authorized = PaymentFactory(status="authorized")
        captured = PaymentFactory(status="captured")
        refunded = PaymentFactory(status="refunded")
        
        assert authorized.status == "authorized"
        assert captured.status == "captured"
        assert refunded.status == "refunded"

    def test_payment_with_tip(self, db):
        """Test payment with tip."""
        payment = PaymentFactory(tip_cents=500)
        
        assert payment.tip_cents == 500

    def test_payment_timestamps(self, db):
        """Test payment timestamp fields."""
        payment = PaymentFactory(status="captured")
        
        assert payment.created_at is not None
        assert payment.authorized_at is not None

    def test_payment_stripe_fields(self, db):
        """Test Stripe-related fields."""
        payment = PaymentFactory(
            stripe_payment_intent_id="pi_test_123",
        )
        
        assert payment.stripe_payment_intent_id == "pi_test_123"
