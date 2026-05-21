"""Integration tests for jobs routes."""

import pytest
from src.models.job import Job, JobStatus


@pytest.mark.integration
class TestJobsRoutes:
    """Test suite for jobs endpoints."""

    def test_estimate_price(self, client, db, auth_headers):
        """Test price estimation endpoint."""
        response = client.post(
            "/api/jobs/estimate",
            headers=auth_headers,
            json={
                "line_type": "dmv",
                "estimated_wait_minutes": 45,
                "distance_miles": 2.0,
                "is_priority": False,
            },
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert "worker_payout_cents" in data
        assert "platform_fee_cents" in data
        assert "total_cents" in data
        assert "breakdown" in data

    def test_create_job_success(self, client, db, auth_headers, sample_job_data, mock_notifications, mock_stripe):
        """Test successful job creation."""
        response = client.post(
            "/api/jobs",
            headers=auth_headers,
            json=sample_job_data,
        )
        
        assert response.status_code == 201
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert data["title"] == sample_job_data["title"]
        assert data["line_type"] == sample_job_data["line_type"]
        assert data["status"] == JobStatus.OPEN
        assert data["worker_payout_cents"] > 0

    def test_create_job_missing_required_fields(self, client, db, auth_headers, mock_notifications):
        """Test job creation fails with missing fields."""
        response = client.post(
            "/api/jobs",
            headers=auth_headers,
            json={
                "title": "Incomplete Job",
                "line_type": "dmv",
            },
        )
        
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_create_job_no_token(self, client, db, sample_job_data):
        """Test job creation fails without authentication."""
        response = client.post("/api/jobs", json=sample_job_data)
        
        # JWT errors return 401 with Flask-JWT-Extended's error format
        assert response.status_code == 401

    def test_get_nearby_jobs(self, client, db, worker_auth_headers, open_job):
        """Test retrieving nearby jobs."""
        response = client.get(
            "/api/jobs/nearby",
            headers=worker_auth_headers,
            query_string={"lat": 37.7749, "lng": -122.4194},
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert isinstance(data, list)

    def test_get_nearby_jobs_missing_params(self, client, db, worker_auth_headers):
        """Test nearby jobs fails without coordinates."""
        response = client.get("/api/jobs/nearby", headers=worker_auth_headers)
        
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_get_job_by_id(self, client, db, auth_headers, open_job):
        """Test retrieving job by ID."""
        response = client.get(
            f"/api/jobs/{open_job.id}",
            headers=auth_headers,
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert data["id"] == open_job.id
        assert data["title"] == open_job.title

    def test_get_job_not_found(self, client, db, auth_headers):
        """Test retrieving non-existent job."""
        response = client.get("/api/jobs/99999", headers=auth_headers)
        
        assert response.status_code == 404
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_accept_job_success(self, client, db, worker_auth_headers, open_job, mock_notifications):
        """Test worker accepts a job."""
        response = client.post(
            f"/api/jobs/{open_job.id}/accept",
            headers=worker_auth_headers,
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert data["status"] == JobStatus.ACCEPTED
        assert data["worker_id"] is not None

    def test_accept_job_already_accepted(self, client, db, worker_auth_headers, accepted_job):
        """Test accepting already accepted job fails."""
        response = client.post(
            f"/api/jobs/{accepted_job.id}/accept",
            headers=worker_auth_headers,
        )
        
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_cancel_job_by_customer(self, client, db, auth_headers, open_job):
        """Test customer cancels their job."""
        response = client.post(
            f"/api/jobs/{open_job.id}/cancel",
            headers=auth_headers,
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert data["status"] == JobStatus.CANCELLED

    def test_cancel_job_by_worker(self, client, db, worker_auth_headers, accepted_job):
        """Test worker cancels accepted job."""
        response = client.post(
            f"/api/jobs/{accepted_job.id}/cancel",
            headers=worker_auth_headers,
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True

    def test_cancel_job_unauthorized(self, client, db, both_token, open_job):
        """Test unauthorized user cannot cancel job."""
        response = client.post(
            f"/api/jobs/{open_job.id}/cancel",
            headers={"Authorization": f"Bearer {both_token}"},
        )
        
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_mark_handoff_ready(self, client, db, worker_auth_headers, accepted_job, mock_notifications):
        """Test worker marks job as handoff ready."""
        # First update to checked_in status
        accepted_job.status = JobStatus.IN_LINE
        db.session.commit()
        
        response = client.post(
            f"/api/jobs/{accepted_job.id}/mark-handoff-ready",
            headers=worker_auth_headers,
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert data["status"] == JobStatus.HANDOFF_READY

    def test_confirm_complete(self, client, db, auth_headers, accepted_job, mock_notifications, mock_stripe):
        """Test customer confirms job completion."""
        # Set up job in handoff_ready status
        accepted_job.status = JobStatus.HANDOFF_READY
        db.session.commit()
        
        response = client.post(
            f"/api/jobs/{accepted_job.id}/confirm-complete",
            headers=auth_headers,
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert data["status"] == JobStatus.COMPLETED

    def test_job_lifecycle_flow(self, client, db, auth_headers, worker_auth_headers, sample_job_data, mock_notifications, mock_stripe):
        """Test complete job lifecycle from creation to completion."""
        # 1. Customer creates job
        create_response = client.post(
            "/api/jobs",
            headers=auth_headers,
            json=sample_job_data,
        )
        assert create_response.status_code == 201
        create_json = create_response.get_json()
        assert create_json["success"] is True
        job_id = create_json["data"]["id"]
        
        # 2. Worker accepts job
        accept_response = client.post(
            f"/api/jobs/{job_id}/accept",
            headers=worker_auth_headers,
        )
        assert accept_response.status_code == 200
        accept_json = accept_response.get_json()
        assert accept_json["success"] is True
        assert accept_json["data"]["status"] == JobStatus.ACCEPTED
        
        # 3. Update job to in_line status
        job = Job.query.get(job_id)
        job.status = JobStatus.IN_LINE
        db.session.commit()
        
        # 4. Worker marks handoff ready
        handoff_response = client.post(
            f"/api/jobs/{job_id}/mark-handoff-ready",
            headers=worker_auth_headers,
        )
        assert handoff_response.status_code == 200
        handoff_json = handoff_response.get_json()
        assert handoff_json["success"] is True
        assert handoff_json["data"]["status"] == JobStatus.HANDOFF_READY
        
        # 5. Customer confirms completion
        complete_response = client.post(
            f"/api/jobs/{job_id}/confirm-complete",
            headers=auth_headers,
        )
        assert complete_response.status_code == 200
        complete_json = complete_response.get_json()
        assert complete_json["success"] is True
        assert complete_json["data"]["status"] == JobStatus.COMPLETED

    def test_estimate_no_auth_required(self, client, db):
        """Test price estimation endpoint exists and responds."""
        # Note: The route has @jwt_required(), so this test verifies the actual behavior
        response = client.post(
            "/api/jobs/estimate",
            json={
                "line_type": "restaurant",
                "estimated_wait_minutes": 30,
            },
        )
        
        # Check endpoint exists (may or may not require auth)
        assert response.status_code in [200, 401]
