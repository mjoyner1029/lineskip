"""Unit tests for the Job model."""

import pytest
from datetime import datetime, timezone
from src.models.job import Job, JobStatus, LineType
from tests.factories import JobFactory, OpenJobFactory, AcceptedJobFactory, CompletedJobFactory, CustomerFactory, WorkerUserFactory


@pytest.mark.unit
class TestJobModel:
    """Test suite for Job model."""

    def test_create_job(self, db, customer_user):
        """Test creating a basic job."""
        job = Job(
            customer_id=customer_user.id,
            title="Wait in DMV line",
            line_type=LineType.DMV,
            place_name="SF DMV Office",
            address="1377 Fell St, San Francisco, CA 94117",
            lat=37.7749,
            lng=-122.4194,
            notes="Please help renew license",
            estimated_wait_minutes=45,
            worker_payout_cents=2500,
            platform_fee_cents=500,
            total_amount_cents=3000,
            status=JobStatus.OPEN,
        )
        db.session.add(job)
        db.session.commit()

        assert job.id is not None
        assert job.customer_id == customer_user.id
        assert job.title == "Wait in DMV line"
        assert job.line_type == LineType.DMV
        assert job.status == JobStatus.OPEN
        assert job.worker_id is None
        assert job.created_at is not None

    def test_job_factory(self, db):
        """Test creating a job with JobFactory."""
        job = JobFactory()
        assert job.id is not None
        assert job.customer_id is not None
        assert job.place_name is not None
        assert job.status == JobStatus.OPEN

    def test_open_job_factory(self, db):
        """Test creating an open job."""
        job = OpenJobFactory()
        assert job.status == JobStatus.OPEN
        assert job.worker_id is None

    def test_accepted_job_factory(self, db):
        """Test creating an accepted job."""
        job = AcceptedJobFactory()
        assert job.status == JobStatus.ACCEPTED
        assert job.worker_id is not None
        assert job.accepted_at is not None

    def test_completed_job_factory(self, db):
        """Test creating a completed job."""
        job = CompletedJobFactory()
        assert job.status == JobStatus.COMPLETED
        assert job.worker_id is not None
        assert job.completed_at is not None

    def test_job_status_constants(self):
        """Test JobStatus constants are defined."""
        assert JobStatus.OPEN == "open"
        assert JobStatus.ACCEPTED == "accepted"
        assert JobStatus.EN_ROUTE == "en_route"
        assert JobStatus.CHECKED_IN == "checked_in"
        assert JobStatus.IN_LINE == "in_line"
        assert JobStatus.HANDOFF_READY == "handoff_ready"
        assert JobStatus.COMPLETED == "completed"
        assert JobStatus.CANCELLED == "cancelled"
        assert JobStatus.DISPUTED == "disputed"

    def test_line_type_constants(self):
        """Test LineType constants are defined."""
        assert LineType.DMV == "dmv"
        assert LineType.RESTAURANT == "restaurant"
        assert LineType.EVENT == "event"
        assert LineType.RETAIL == "retail"
        assert LineType.OTHER == "other"

    def test_job_to_dict(self, db):
        """Test job to_dict serialization."""
        job = JobFactory(
            title="Test Job",
            line_type=LineType.RESTAURANT,
            place_name="Test Restaurant",
        )
        
        job_dict = job.to_dict()
        
        assert job_dict["id"] == job.id
        assert job_dict["customer_id"] == job.customer_id
        assert job_dict["title"] == "Test Job"
        assert job_dict["line_type"] == LineType.RESTAURANT
        assert job_dict["place_name"] == "Test Restaurant"
        assert job_dict["status"] == JobStatus.OPEN

    def test_job_with_worker(self, db):
        """Test job assigned to a worker."""
        job = AcceptedJobFactory()
        
        assert job.worker_id is not None
        assert job.worker is not None
        assert job.worker.role in ("worker", "both")

    def test_job_pricing_fields(self, db):
        """Test job pricing fields are stored correctly."""
        job = JobFactory(
            worker_payout_cents=2500,
            platform_fee_cents=500,
            total_amount_cents=3000,
            is_priority=True,
            distance_bonus_cents=300,
        )
        
        assert job.worker_payout_cents == 2500
        assert job.platform_fee_cents == 500
        assert job.total_amount_cents == 3000
        assert job.is_priority is True
        assert job.distance_bonus_cents == 300

    def test_job_timestamps(self, db):
        """Test job timestamp fields."""
        job = CompletedJobFactory()
        
        assert job.created_at is not None
        assert job.accepted_at is not None
        assert job.completed_at is not None
        assert isinstance(job.created_at, datetime)

    def test_job_geolocation(self, db):
        """Test job geolocation fields."""
        job = JobFactory(
            lat=37.7749,
            lng=-122.4194,
            address="123 Market St, SF, CA",
        )
        
        assert job.lat == 37.7749
        assert job.lng == -122.4194
        assert "Market St" in job.address

    def test_job_lifecycle_open_to_accepted(self, db):
        """Test job status transition from open to accepted."""
        job = OpenJobFactory()
        worker = WorkerUserFactory()
        
        assert job.status == JobStatus.OPEN
        
        job.status = JobStatus.ACCEPTED
        job.worker_id = worker.id
        job.accepted_at = datetime.now(timezone.utc)
        db.session.commit()
        
        assert job.status == JobStatus.ACCEPTED
        assert job.worker_id == worker.id
        assert job.accepted_at is not None

    def test_job_lifecycle_accepted_to_completed(self, db):
        """Test job status transition from accepted to completed."""
        job = AcceptedJobFactory()
        
        assert job.status == JobStatus.ACCEPTED
        
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now(timezone.utc)
        db.session.commit()
        
        assert job.status == JobStatus.COMPLETED
        assert job.completed_at is not None

    def test_job_cancellation(self, db):
        """Test job cancellation."""
        job = OpenJobFactory()
        
        job.status = JobStatus.CANCELLED
        job.cancelled_at = datetime.now(timezone.utc)
        db.session.commit()
        
        assert job.status == JobStatus.CANCELLED
        assert job.cancelled_at is not None

    def test_job_relationships(self, db):
        """Test job relationships are set up correctly."""
        job = JobFactory()
        
        assert hasattr(job, 'customer')
        assert hasattr(job, 'updates')
        assert hasattr(job, 'payment')
        assert hasattr(job, 'ratings')
        assert job.customer is not None

    def test_job_optional_fields(self, db):
        """Test job with optional fields."""
        job = JobFactory(
            title=None,
            notes=None,
            customer_arrival_eta_minutes=None,
        )
        
        assert job.title is None
        assert job.notes is None
        assert job.customer_arrival_eta_minutes is None

    def test_job_estimated_wait_minutes(self, db):
        """Test job estimated wait minutes."""
        job = JobFactory(estimated_wait_minutes=90)
        assert job.estimated_wait_minutes == 90

    def test_job_line_types(self, db):
        """Test creating jobs with different line types."""
        dmv_job = JobFactory(line_type=LineType.DMV)
        restaurant_job = JobFactory(line_type=LineType.RESTAURANT)
        event_job = JobFactory(line_type=LineType.EVENT)
        retail_job = JobFactory(line_type=LineType.RETAIL)
        other_job = JobFactory(line_type=LineType.OTHER)
        
        assert dmv_job.line_type == LineType.DMV
        assert restaurant_job.line_type == LineType.RESTAURANT
        assert event_job.line_type == LineType.EVENT
        assert retail_job.line_type == LineType.RETAIL
        assert other_job.line_type == LineType.OTHER
