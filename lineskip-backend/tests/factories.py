"""
Factory Boy factories for generating test data.

These factories use faker to generate realistic test data and make it
easy to create model instances with customizable attributes.
"""

import factory
from factory import Faker, SubFactory, LazyAttribute
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash
from src.extensions import db
from src.models.user import User
from src.models.job import Job, JobStatus, LineType
from src.models.worker_profile import WorkerProfile
from src.models.payment import Payment
from src.models.rating import Rating
from src.models.job_update import JobUpdate


class BaseFactory(factory.alchemy.SQLAlchemyModelFactory):
    """Base factory with common configuration."""
    
    class Meta:
        abstract = True
        sqlalchemy_session = db.session
        sqlalchemy_session_persistence = "commit"


class UserFactory(BaseFactory):
    """Factory for creating User instances."""
    
    class Meta:
        model = User
    
    full_name = Faker("name")
    email = Faker("email")
    phone = Faker("phone_number")
    role = "customer"
    password_hash = LazyAttribute(lambda _: generate_password_hash("TestPass123!"))
    is_active = True
    rating_avg = 0.0
    rating_count = 0
    created_at = LazyAttribute(lambda _: datetime.now(timezone.utc))
    updated_at = LazyAttribute(lambda _: datetime.now(timezone.utc))


class CustomerFactory(UserFactory):
    """Factory for creating customer users."""
    role = "customer"


class WorkerUserFactory(UserFactory):
    """Factory for creating worker users (with profile)."""
    role = "worker"
    
    @factory.post_generation
    def create_profile(obj, create, extracted, **kwargs):
        if create:
            WorkerProfileFactory(user_id=obj.id)


class WorkerProfileFactory(BaseFactory):
    """Factory for creating WorkerProfile instances."""
    
    class Meta:
        model = WorkerProfile
    
    user_id = factory.Sequence(lambda n: n)
    is_online = True
    is_verified = False
    background_status = "pending"
    current_lat = 37.7749
    current_lng = -122.4194
    last_location_at = LazyAttribute(lambda _: datetime.now(timezone.utc))
    created_at = LazyAttribute(lambda _: datetime.now(timezone.utc))
    updated_at = LazyAttribute(lambda _: datetime.now(timezone.utc))


class JobFactory(BaseFactory):
    """Factory for creating Job instances."""
    
    class Meta:
        model = Job
    
    customer = SubFactory(CustomerFactory)
    customer_id = LazyAttribute(lambda obj: obj.customer.id)
    
    title = Faker("sentence", nb_words=4)
    line_type = LineType.OTHER
    place_name = Faker("company")
    address = Faker("address")
    lat = Faker("latitude")
    lng = Faker("longitude")
    notes = Faker("text", max_nb_chars=200)
    
    estimated_wait_minutes = 30
    customer_arrival_eta_minutes = 45
    
    worker_payout_cents = 2000
    platform_fee_cents = 400
    total_amount_cents = 2400
    time_of_day_label = "Standard"
    is_priority = False
    distance_bonus_cents = 0
    
    status = JobStatus.OPEN
    created_at = LazyAttribute(lambda _: datetime.now(timezone.utc))


class OpenJobFactory(JobFactory):
    """Factory for open jobs."""
    status = JobStatus.OPEN
    worker_id = None


class AcceptedJobFactory(JobFactory):
    """Factory for accepted jobs."""
    status = JobStatus.ACCEPTED
    worker = SubFactory(WorkerUserFactory)
    worker_id = LazyAttribute(lambda obj: obj.worker.id)
    accepted_at = LazyAttribute(lambda _: datetime.now(timezone.utc))


class CompletedJobFactory(JobFactory):
    """Factory for completed jobs."""
    status = JobStatus.COMPLETED
    worker = SubFactory(WorkerUserFactory)
    worker_id = LazyAttribute(lambda obj: obj.worker.id)
    accepted_at = LazyAttribute(lambda _: datetime.now(timezone.utc))
    completed_at = LazyAttribute(lambda _: datetime.now(timezone.utc))


class PaymentFactory(BaseFactory):
    """Factory for creating Payment instances."""
    
    class Meta:
        model = Payment
    
    job = SubFactory(JobFactory)
    job_id = LazyAttribute(lambda obj: obj.job.id)
    customer_id = LazyAttribute(lambda obj: obj.job.customer_id)
    worker_id = None
    
    subtotal_cents = LazyAttribute(lambda obj: obj.job.worker_payout_cents if hasattr(obj.job, 'worker_payout_cents') else 5000)
    platform_fee_cents = LazyAttribute(lambda obj: obj.job.platform_fee_cents if hasattr(obj.job, 'platform_fee_cents') else 750)
    tip_cents = 0
    total_cents = LazyAttribute(lambda obj: obj.subtotal_cents + obj.platform_fee_cents + obj.tip_cents)
    
    status = "authorized"
    stripe_payment_intent_id = Faker("uuid4")
    
    authorized_at = LazyAttribute(lambda _: datetime.now(timezone.utc))
    captured_at = None
    refunded_at = None
    created_at = LazyAttribute(lambda _: datetime.now(timezone.utc))


class RatingFactory(BaseFactory):
    """Factory for creating Rating instances."""
    
    class Meta:
        model = Rating
    
    job = SubFactory(CompletedJobFactory)
    job_id = LazyAttribute(lambda obj: obj.job.id)
    rater_id = LazyAttribute(lambda obj: obj.job.customer_id)
    rated_user_id = LazyAttribute(lambda obj: obj.job.worker_id)
    
    stars = 5
    review = Faker("text", max_nb_chars=200)
    created_at = LazyAttribute(lambda _: datetime.now(timezone.utc))


class JobUpdateFactory(BaseFactory):
    """Factory for creating JobUpdate instances."""
    
    class Meta:
        model = JobUpdate
    
    job = SubFactory(AcceptedJobFactory)
    job_id = LazyAttribute(lambda obj: obj.job.id)
    user_id = LazyAttribute(lambda obj: obj.job.worker_id)
    
    update_type = "status"
    note = Faker("text", max_nb_chars=100)
    
    lat = None
    lng = None
    photo_url = None
    
    created_at = LazyAttribute(lambda _: datetime.now(timezone.utc))
