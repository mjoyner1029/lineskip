"""
Pytest configuration and fixtures for LineSkip backend tests.

This module provides shared fixtures for:
- Flask app and test client
- Database setup and teardown
- User and job factories
- Authentication helpers
- Mock external services (Stripe, AWS S3, notifications)
"""

import pytest
from datetime import datetime, timezone
from flask_jwt_extended import create_access_token
from src.app import create_app
from src.extensions import db as _db
from src.models.user import User
from src.models.job import Job
from src.models.worker_profile import WorkerProfile
from src.models.payment import Payment
from src.models.rating import Rating
from src.models.job_update import JobUpdate


# ----------------------------------------------------------------- App Setup ---

@pytest.fixture(scope="session")
def app():
    """Create and configure a Flask app instance for testing."""
    app = create_app("testing")
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    
    with app.app_context():
        yield app


@pytest.fixture(scope="function")
def db(app):
    """
    Provide a fresh database for each test.
    Creates all tables before test, drops them after.
    """
    with app.app_context():
        _db.create_all()
        yield _db
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope="function")
def client(app, db):
    """Provide a test client for making requests."""
    return app.test_client()


# ---------------------------------------------------------- User Factories ---

@pytest.fixture
def customer_user(db):
    """Create a customer user for testing."""
    user = User(
        full_name="John Customer",
        email="customer@test.com",
        phone="+15551234567",
        role="customer",
    )
    user.set_password("SecurePass123!")
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def worker_user(db):
    """Create a worker user with profile for testing."""
    user = User(
        full_name="Jane Worker",
        email="worker@test.com",
        phone="+15559876543",
        role="worker",
    )
    user.set_password("SecurePass123!")
    db.session.add(user)
    db.session.flush()
    
    profile = WorkerProfile(
        user_id=user.id,
        is_online=True,
        current_lat=37.7749,
        current_lng=-122.4194,
    )
    db.session.add(profile)
    db.session.commit()
    return user


@pytest.fixture
def both_user(db):
    """Create a user with both customer and worker roles."""
    user = User(
        full_name="Alex Both",
        email="both@test.com",
        phone="+15555555555",
        role="both",
    )
    user.set_password("SecurePass123!")
    db.session.add(user)
    db.session.flush()
    
    profile = WorkerProfile(user_id=user.id)
    db.session.add(profile)
    db.session.commit()
    return user


@pytest.fixture
def admin_user(db):
    """Create an admin user for testing."""
    user = User(
        full_name="Admin User",
        email="admin@test.com",
        phone="+15551111111",
        role="admin",
    )
    user.set_password("AdminPass123!")
    db.session.add(user)
    db.session.commit()
    return user


# ----------------------------------------------------------- Auth Helpers ---

@pytest.fixture
def customer_token(app, customer_user):
    """Generate a JWT token for the customer user."""
    with app.app_context():
        return create_access_token(identity=str(customer_user.id))


@pytest.fixture
def worker_token(app, worker_user):
    """Generate a JWT token for the worker user."""
    with app.app_context():
        return create_access_token(identity=str(worker_user.id))


@pytest.fixture
def both_token(app, both_user):
    """Generate a JWT token for the both user."""
    with app.app_context():
        return create_access_token(identity=str(both_user.id))


@pytest.fixture
def admin_token(app, admin_user):
    """Generate a JWT token for the admin user."""
    with app.app_context():
        return create_access_token(identity=str(admin_user.id))


@pytest.fixture
def auth_headers(customer_token):
    """Provide authorization headers for customer."""
    return {"Authorization": f"Bearer {customer_token}"}


@pytest.fixture
def worker_auth_headers(worker_token):
    """Provide authorization headers for worker."""
    return {"Authorization": f"Bearer {worker_token}"}


# ------------------------------------------------------------ Job Fixtures ---

@pytest.fixture
def sample_job_data():
    """Sample job creation data."""
    return {
        "title": "Wait in DMV line",
        "line_type": "dmv",
        "place_name": "SF DMV Office",
        "address": "1377 Fell St, San Francisco, CA 94117",
        "lat": 37.7749,
        "lng": -122.4194,
        "notes": "Please help me renew my license",
        "estimated_wait_minutes": 45,
        "customer_arrival_eta_minutes": 60,
    }


@pytest.fixture
def open_job(db, customer_user):
    """Create an open job for testing."""
    job = Job(
        customer_id=customer_user.id,
        title="Wait in DMV line",
        line_type="dmv",
        place_name="SF DMV Office",
        address="1377 Fell St, San Francisco, CA 94117",
        lat=37.7749,
        lng=-122.4194,
        notes="Please help me renew my license",
        estimated_wait_minutes=45,
        worker_payout_cents=2500,
        platform_fee_cents=500,
        total_amount_cents=3000,
        status="open",
    )
    db.session.add(job)
    db.session.commit()
    return job


@pytest.fixture
def accepted_job(db, customer_user, worker_user):
    """Create an accepted job for testing."""
    job = Job(
        customer_id=customer_user.id,
        worker_id=worker_user.id,
        title="Wait in restaurant line",
        line_type="restaurant",
        place_name="Popular Brunch Spot",
        address="123 Main St, San Francisco, CA",
        lat=37.7849,
        lng=-122.4094,
        estimated_wait_minutes=30,
        worker_payout_cents=2000,
        platform_fee_cents=400,
        total_amount_cents=2400,
        status="accepted",
        accepted_at=datetime.now(timezone.utc),
    )
    db.session.add(job)
    db.session.commit()
    return job


@pytest.fixture
def completed_job(db, customer_user, worker_user):
    """Create a completed job for testing."""
    job = Job(
        customer_id=customer_user.id,
        worker_id=worker_user.id,
        title="Wait at concert venue",
        line_type="event",
        place_name="Concert Hall",
        address="456 Music Ave, San Francisco, CA",
        lat=37.7949,
        lng=-122.3994,
        estimated_wait_minutes=60,
        worker_payout_cents=3500,
        platform_fee_cents=700,
        total_amount_cents=4200,
        status="completed",
        accepted_at=datetime.now(timezone.utc),
        completed_at=datetime.now(timezone.utc),
    )
    db.session.add(job)
    db.session.commit()
    return job


# --------------------------------------------------------- Payment Fixtures ---

@pytest.fixture
def payment(db, open_job):
    """Create a payment for testing."""
    payment = Payment(
        job_id=open_job.id,
        customer_id=open_job.customer_id,
        subtotal_cents=2500,
        platform_fee_cents=500,
        tip_cents=0,
        total_cents=3000,
        status="authorized",
        stripe_payment_intent_id="pi_test_123456",
    )
    db.session.add(payment)
    db.session.commit()
    return payment


# --------------------------------------------------------- Rating Fixtures ---

@pytest.fixture
def rating(db, completed_job, customer_user, worker_user):
    """Create a rating for testing."""
    rating = Rating(
        job_id=completed_job.id,
        rater_id=customer_user.id,
        rated_user_id=worker_user.id,
        stars=5,
        review="Great job, very professional!",
    )
    db.session.add(rating)
    db.session.commit()
    return rating


# ------------------------------------------------------- Job Update Fixtures ---

@pytest.fixture
def job_update(db, accepted_job, worker_user):
    """Create a job update for testing."""
    update = JobUpdate(
        job_id=accepted_job.id,
        user_id=worker_user.id,
        update_type="status",
        note="I'm on my way! ETA 10 minutes",
    )
    db.session.add(update)
    db.session.commit()
    return update


# ------------------------------------------------------------- Mock Services ---

@pytest.fixture
def mock_stripe(mocker):
    """Mock Stripe API calls."""
    mock_payment_intent = mocker.Mock()
    mock_payment_intent.id = "pi_test_123456"
    mock_payment_intent.status = "requires_capture"
    mock_payment_intent.amount = 3000
    
    mocker.patch(
        "stripe.PaymentIntent.create",
        return_value=mock_payment_intent
    )
    mocker.patch(
        "stripe.PaymentIntent.capture",
        return_value=mock_payment_intent
    )
    mocker.patch(
        "stripe.PaymentIntent.cancel",
        return_value=mock_payment_intent
    )
    return mock_payment_intent


@pytest.fixture
def mock_s3(mocker):
    """Mock AWS S3 calls."""
    mock_s3_client = mocker.Mock()
    mock_s3_client.upload_fileobj.return_value = None
    mock_s3_client.generate_presigned_url.return_value = "https://s3.amazonaws.com/test-bucket/test-photo.jpg"
    
    mocker.patch("boto3.client", return_value=mock_s3_client)
    return mock_s3_client


@pytest.fixture
def mock_notifications(mocker):
    """Mock notification service."""
    mocker.patch("src.services.notification_service.NotificationService.notify_request_live")
    mocker.patch("src.services.notification_service.NotificationService.notify_worker_accepted")
    mocker.patch("src.services.notification_service.NotificationService.notify_handoff_ready")
    mocker.patch("src.services.notification_service.NotificationService.notify_job_completed")


@pytest.fixture
def mock_socketio(mocker):
    """Mock Socket.IO emissions."""
    return mocker.patch("src.extensions.socketio.emit")


# --------------------------------------------------------- Helper Functions ---

def create_user(
    db,
    full_name="Test User",
    email="test@example.com",
    phone="+15551234567",
    password="TestPass123!",
    role="customer"
):
    """Helper to create a user with custom attributes."""
    user = User(
        full_name=full_name,
        email=email,
        phone=phone,
        role=role,
    )
    user.set_password(password)
    db.session.add(user)
    
    if role in ("worker", "both"):
        db.session.flush()
        profile = WorkerProfile(user_id=user.id)
        db.session.add(profile)
    
    db.session.commit()
    return user


def create_job(
    db,
    customer_id,
    worker_id=None,
    status="open",
    **kwargs
):
    """Helper to create a job with custom attributes."""
    defaults = {
        "title": "Test Job",
        "line_type": "other",
        "place_name": "Test Place",
        "address": "123 Test St",
        "lat": 37.7749,
        "lng": -122.4194,
        "estimated_wait_minutes": 30,
        "worker_payout_cents": 2000,
        "platform_fee_cents": 400,
        "total_amount_cents": 2400,
        "status": status,
    }
    defaults.update(kwargs)
    
    job = Job(customer_id=customer_id, worker_id=worker_id, **defaults)
    db.session.add(job)
    db.session.commit()
    return job


# Export helper functions for use in tests
@pytest.fixture
def create_user_helper(db):
    """Provide create_user helper function."""
    def _create_user(**kwargs):
        return create_user(db, **kwargs)
    return _create_user


@pytest.fixture
def create_job_helper(db):
    """Provide create_job helper function."""
    def _create_job(**kwargs):
        return create_job(db, **kwargs)
    return _create_job
