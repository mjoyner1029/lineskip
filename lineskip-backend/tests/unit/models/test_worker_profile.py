"""Unit tests for WorkerProfile model."""

import pytest
from datetime import datetime, timezone
from src.models.worker_profile import WorkerProfile
from tests.factories import WorkerUserFactory, WorkerProfileFactory


@pytest.mark.unit
class TestWorkerProfileModel:
    """Test suite for WorkerProfile model."""

    def test_create_worker_profile(self, db, worker_user):
        """Test creating a worker profile."""
        assert worker_user.worker_profile is not None
        profile = worker_user.worker_profile
        
        assert profile.user_id == worker_user.id
        assert profile.is_online is not None
        assert isinstance(profile.is_online, bool)

    def test_worker_profile_factory(self, db):
        """Test creating profile with factory."""
        profile = WorkerProfileFactory()
        
        assert profile.id is not None
        assert profile.user_id is not None
        assert isinstance(profile.is_online, bool)

    def test_worker_profile_location(self, db):
        """Test worker profile location fields."""
        profile = WorkerProfileFactory(
            current_lat=37.7749,
            current_lng=-122.4194,
        )
        
        assert profile.current_lat == 37.7749
        assert profile.current_lng == -122.4194

    def test_worker_profile_availability(self, db):
        """Test setting worker online status."""
        profile = WorkerProfileFactory(is_online=False)
        
        assert profile.is_online is False
        
        profile.is_online = True
        db.session.commit()
        
        assert profile.is_online is True

    def test_worker_profile_verification(self, db):
        """Test worker verification status."""
        profile = WorkerProfileFactory(
            is_verified=False,
            background_status="pending",
        )
        
        assert profile.is_verified is False
        assert profile.background_status == "pending"
        
        profile.is_verified = True
        profile.background_status = "approved"
        db.session.commit()
        
        assert profile.is_verified is True
        assert profile.background_status == "approved"

    def test_worker_profile_payout_account(self, db):
        """Test worker payout account field."""
        payout_id = "acct_123456"
        profile = WorkerProfileFactory(payout_account_id=payout_id)
        
        assert profile.payout_account_id == payout_id

    def test_worker_profile_last_location_at(self, db):
        """Test last location timestamp."""
        profile = WorkerProfileFactory()
        
        assert profile.last_location_at is not None
        assert isinstance(profile.last_location_at, datetime)

    def test_worker_profile_timestamps(self, db):
        """Test profile creation and update timestamps."""
        profile = WorkerProfileFactory()
        
        assert profile.created_at is not None
        assert profile.updated_at is not None
        assert isinstance(profile.created_at, datetime)
        assert isinstance(profile.updated_at, datetime)
