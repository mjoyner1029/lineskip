"""Unit tests for JobService."""

import pytest
from datetime import datetime, timezone
from src.services.job_service import JobService
from src.models.job import Job, JobStatus
from tests.factories import OpenJobFactory, AcceptedJobFactory, CustomerFactory, WorkerUserFactory


@pytest.mark.unit
class TestJobService:
    """Test suite for JobService."""

    def test_create_job_success(self, db, customer_user):
        """Test successful job creation."""
        job_data = {
            "title": "Wait in DMV line",
            "line_type": "dmv",
            "place_name": "SF DMV Office",
            "address": "1377 Fell St, San Francisco, CA 94117",
            "lat": 37.7749,
            "lng": -122.4194,
            "notes": "Help me renew license",
            "estimated_wait_minutes": 45,
            "customer_arrival_eta_minutes": 60,
        }
        
        job, error = JobService.create_job(customer_user.id, job_data)
        
        assert error is None
        assert job is not None
        assert job.id is not None
        assert job.customer_id == customer_user.id
        assert job.title == "Wait in DMV line"
        assert job.line_type == "dmv"
        assert job.status == JobStatus.OPEN
        assert job.worker_payout_cents > 0
        assert job.platform_fee_cents > 0
        assert job.total_amount_cents > 0

    def test_create_job_pricing_calculated(self, db, customer_user):
        """Test that pricing is calculated for new jobs."""
        job_data = {
            "place_name": "Test Place",
            "address": "123 Test St",
            "lat": 37.7749,
            "lng": -122.4194,
            "line_type": "restaurant",
            "estimated_wait_minutes": 30,
        }
        
        job, error = JobService.create_job(customer_user.id, job_data)
        
        assert error is None
        assert job.worker_payout_cents >= 1500  # Min $15
        assert job.platform_fee_cents >= 400  # Min $4
        assert job.total_amount_cents == job.worker_payout_cents + job.platform_fee_cents

    def test_get_nearby_jobs(self, db):
        """Test retrieving nearby open jobs."""
        # Create jobs at different locations
        OpenJobFactory(lat=37.7749, lng=-122.4194)  # SF
        OpenJobFactory(lat=37.7849, lng=-122.4094)  # Nearby
        OpenJobFactory(lat=40.7128, lng=-74.0060)   # NYC - far away
        
        # Search from SF location
        nearby = JobService.get_nearby_jobs(37.7749, -122.4194, radius_km=10)
        
        # Should find 2 nearby jobs
        assert len(nearby) == 2
        assert all("distance_km" in job for job in nearby)
        assert all("distance_miles" in job for job in nearby)

    def test_get_nearby_jobs_sorted_by_distance(self, db):
        """Test nearby jobs are sorted by distance."""
        # Create jobs at different distances
        OpenJobFactory(lat=37.7749, lng=-122.4194)  # Very close
        OpenJobFactory(lat=37.7950, lng=-122.4000)  # Further
        
        nearby = JobService.get_nearby_jobs(37.7749, -122.4194, radius_km=25)
        
        # Should be sorted by distance
        assert len(nearby) >= 2
        distances = [job["distance_km"] for job in nearby]
        assert distances == sorted(distances)

    def test_get_nearby_jobs_only_open_status(self, db):
        """Test only open jobs are returned."""
        OpenJobFactory(lat=37.7749, lng=-122.4194)
        AcceptedJobFactory(lat=37.7749, lng=-122.4194)
        
        nearby = JobService.get_nearby_jobs(37.7749, -122.4194, radius_km=10)
        
        # Should only find the open job
        assert len(nearby) == 1

    def test_accept_job_success(self, db):
        """Test worker successfully accepts a job."""
        job = OpenJobFactory()
        worker = WorkerUserFactory()
        
        result_job, error = JobService.accept_job(job.id, worker.id)
        
        assert error is None
        assert result_job.status == JobStatus.ACCEPTED
        assert result_job.worker_id == worker.id
        assert result_job.accepted_at is not None

    def test_accept_job_not_found(self, db):
        """Test accepting non-existent job fails."""
        worker = WorkerUserFactory()
        
        job, error = JobService.accept_job(99999, worker.id)
        
        assert job is None
        assert error == "Job not found"

    def test_accept_job_already_accepted(self, db):
        """Test accepting already accepted job fails."""
        job = AcceptedJobFactory()
        worker = WorkerUserFactory()
        
        result_job, error = JobService.accept_job(job.id, worker.id)
        
        assert result_job is None
        assert error == "Job is no longer available"

    def test_accept_job_worker_without_profile(self, db, customer_user):
        """Test accepting job without worker profile fails."""
        job = OpenJobFactory()
        
        result_job, error = JobService.accept_job(job.id, customer_user.id)
        
        assert result_job is None
        assert error == "Worker profile not found"

    def test_cancel_job_by_customer(self, db):
        """Test customer can cancel their job."""
        job = OpenJobFactory()
        
        result_job, error = JobService.cancel_job(job.id, job.customer_id)
        
        assert error is None
        assert result_job.status == JobStatus.CANCELLED
        assert result_job.cancelled_at is not None

    def test_cancel_job_by_worker(self, db):
        """Test worker can cancel accepted job."""
        job = AcceptedJobFactory()
        
        result_job, error = JobService.cancel_job(job.id, job.worker_id)
        
        assert error is None
        assert result_job.status == JobStatus.CANCELLED

    def test_cancel_job_not_found(self, db):
        """Test cancelling non-existent job fails."""
        job, error = JobService.cancel_job(99999, 1)
        
        assert job is None
        assert error == "Job not found"

    def test_cancel_job_unauthorized(self, db):
        """Test unauthorized user cannot cancel job."""
        job = OpenJobFactory()
        unauthorized_user = CustomerFactory()
        
        result_job, error = JobService.cancel_job(job.id, unauthorized_user.id)
        
        assert result_job is None
        assert error == "Not authorized to cancel this job"

    def test_cancel_already_completed_job(self, db):
        """Test cannot cancel completed job."""
        job = OpenJobFactory()
        job.status = JobStatus.COMPLETED
        db.session.commit()
        
        result_job, error = JobService.cancel_job(job.id, job.customer_id)
        
        assert result_job is None
        assert error == "Job cannot be cancelled"

    def test_mark_handoff_ready_success(self, db):
        """Test worker marks job as handoff ready."""
        job = AcceptedJobFactory()
        job.status = JobStatus.IN_LINE
        db.session.commit()
        
        result_job, error = JobService.mark_handoff_ready(job.id, job.worker_id)
        
        assert error is None
        assert result_job.status == JobStatus.HANDOFF_READY

    def test_mark_handoff_ready_not_found(self, db):
        """Test marking non-existent job fails."""
        job, error = JobService.mark_handoff_ready(99999, 1)
        
        assert job is None
        assert error == "Job not found"

    def test_mark_handoff_ready_unauthorized(self, db):
        """Test only assigned worker can mark handoff ready."""
        job = AcceptedJobFactory()
        other_worker = WorkerUserFactory()
        
        result_job, error = JobService.mark_handoff_ready(job.id, other_worker.id)
        
        assert result_job is None
        assert error == "Not authorized"

    def test_mark_handoff_ready_wrong_status(self, db):
        """Test can only mark handoff ready from correct status."""
        job = AcceptedJobFactory()
        # AcceptedJob is in 'accepted' status, need to be in 'checked_in' or 'in_line'
        
        result_job, error = JobService.mark_handoff_ready(job.id, job.worker_id)
        
        assert result_job is None
        assert "must be checked in or in line first" in error

    def test_confirm_complete_success(self, db):
        """Test customer confirms job completion."""
        job = AcceptedJobFactory()
        job.status = JobStatus.HANDOFF_READY
        db.session.commit()
        
        result_job, error = JobService.confirm_complete(job.id, job.customer_id)
        
        assert error is None
        assert result_job.status == JobStatus.COMPLETED
        assert result_job.completed_at is not None

    def test_confirm_complete_not_found(self, db):
        """Test confirming non-existent job fails."""
        job, error = JobService.confirm_complete(99999, 1)
        
        assert job is None
        assert error == "Job not found"

    def test_confirm_complete_unauthorized(self, db):
        """Test only customer can confirm completion."""
        job = AcceptedJobFactory()
        job.status = JobStatus.HANDOFF_READY
        db.session.commit()
        
        other_user = CustomerFactory()
        result_job, error = JobService.confirm_complete(job.id, other_user.id)
        
        assert result_job is None
        assert error == "Not authorized"

    def test_confirm_complete_wrong_status(self, db):
        """Test can only confirm from handoff_ready status."""
        job = AcceptedJobFactory()
        
        result_job, error = JobService.confirm_complete(job.id, job.customer_id)
        
        assert result_job is None
        assert "must be in handoff-ready status" in error

    def test_get_user_jobs_as_customer(self, db):
        """Test retrieving jobs as customer."""
        customer = CustomerFactory()
        OpenJobFactory(customer=customer)
        AcceptedJobFactory(customer=customer)
        
        jobs = JobService.get_user_jobs(customer.id, role="customer")
        
        assert len(jobs) == 2

    def test_get_user_jobs_as_worker(self, db):
        """Test retrieving jobs as worker."""
        worker = WorkerUserFactory()
        AcceptedJobFactory(worker=worker)
        AcceptedJobFactory(worker=worker)
        
        jobs = JobService.get_user_jobs(worker.id, role="worker")
        
        assert len(jobs) == 2

    def test_get_user_jobs_with_status_filter(self, db):
        """Test filtering jobs by status."""
        customer = CustomerFactory()
        OpenJobFactory(customer=customer)
        job2 = AcceptedJobFactory(customer=customer)
        job2.status = JobStatus.COMPLETED
        db.session.commit()
        
        completed_jobs = JobService.get_user_jobs(
            customer.id, role="customer", status_filter=JobStatus.COMPLETED
        )
        
        assert len(completed_jobs) == 1
        assert completed_jobs[0].status == JobStatus.COMPLETED
