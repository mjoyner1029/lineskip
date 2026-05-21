"""Unit tests for the User model."""

import pytest
from datetime import datetime, timezone
from src.models.user import User
from tests.factories import UserFactory, CustomerFactory, WorkerUserFactory


@pytest.mark.unit
class TestUserModel:
    """Test suite for User model."""

    def test_create_user(self, db):
        """Test creating a basic user."""
        user = User(
            full_name="Test User",
            email="test@example.com",
            phone="+15551234567",
            role="customer",
        )
        user.set_password("SecurePass123!")
        db.session.add(user)
        db.session.commit()

        assert user.id is not None
        assert user.full_name == "Test User"
        assert user.email == "test@example.com"
        assert user.phone == "+15551234567"
        assert user.role == "customer"
        assert user.is_active is True
        assert user.rating_avg == 0.0
        assert user.rating_count == 0
        assert user.created_at is not None

    def test_user_factory(self, db):
        """Test creating a user with UserFactory."""
        user = UserFactory()
        assert user.id is not None
        assert user.full_name is not None
        assert user.email is not None
        assert user.is_active is True

    def test_customer_factory(self, db):
        """Test creating a customer with CustomerFactory."""
        customer = CustomerFactory()
        assert customer.role == "customer"

    def test_worker_factory(self, db):
        """Test creating a worker with WorkerUserFactory."""
        worker = WorkerUserFactory()
        assert worker.role == "worker"
        assert worker.worker_profile is not None

    def test_set_password(self, db):
        """Test password hashing."""
        user = UserFactory(role="customer")
        user.set_password("NewPassword123!")
        
        assert user.password_hash is not None
        assert user.password_hash != "NewPassword123!"
        assert len(user.password_hash) > 20

    def test_check_password_correct(self, db):
        """Test password verification with correct password."""
        user = UserFactory()
        user.set_password("CorrectPass123!")
        db.session.commit()
        
        assert user.check_password("CorrectPass123!") is True

    def test_check_password_incorrect(self, db):
        """Test password verification with incorrect password."""
        user = UserFactory()
        user.set_password("CorrectPass123!")
        db.session.commit()
        
        assert user.check_password("WrongPass123!") is False

    def test_unique_email(self, db):
        """Test that email must be unique."""
        email = "duplicate@test.com"
        UserFactory(email=email)
        
        with pytest.raises(Exception):  # IntegrityError
            UserFactory(email=email)
            db.session.commit()

    def test_unique_phone(self, db):
        """Test that phone must be unique."""
        phone = "+15551111111"
        UserFactory(phone=phone)
        
        with pytest.raises(Exception):  # IntegrityError
            UserFactory(phone=phone)
            db.session.commit()

    def test_to_dict(self, db):
        """Test to_dict serialization."""
        user = UserFactory(
            full_name="John Doe",
            email="john@example.com",
            phone="+15551234567",
            role="customer",
        )
        
        user_dict = user.to_dict()
        
        assert user_dict["id"] == user.id
        assert user_dict["full_name"] == "John Doe"
        assert user_dict["email"] == "john@example.com"
        assert user_dict["phone"] == "+15551234567"
        assert user_dict["role"] == "customer"
        assert user_dict["is_active"] is True
        assert "password_hash" not in user_dict
        assert "created_at" in user_dict

    def test_to_public_dict(self, db):
        """Test to_public_dict serialization (limited info)."""
        user = UserFactory(
            full_name="Jane Doe",
            rating_avg=4.5,
            rating_count=10,
        )
        
        public_dict = user.to_public_dict()
        
        assert public_dict["id"] == user.id
        assert public_dict["full_name"] == "Jane Doe"
        assert public_dict["rating_avg"] == 4.5
        assert public_dict["rating_count"] == 10
        assert "email" not in public_dict
        assert "phone" not in public_dict
        assert "password_hash" not in public_dict

    def test_user_role_customer(self, db):
        """Test creating a customer role user."""
        user = UserFactory(role="customer")
        assert user.role == "customer"

    def test_user_role_worker(self, db):
        """Test creating a worker role user."""
        user = UserFactory(role="worker")
        assert user.role == "worker"

    def test_user_role_both(self, db):
        """Test creating a user with both roles."""
        user = UserFactory(role="both")
        assert user.role == "both"

    def test_inactive_user(self, db):
        """Test creating an inactive user."""
        user = UserFactory(is_active=False)
        assert user.is_active is False

    def test_user_with_rating(self, db):
        """Test user with rating information."""
        user = UserFactory(rating_avg=4.8, rating_count=25)
        assert user.rating_avg == 4.8
        assert user.rating_count == 25

    def test_user_profile_photo(self, db):
        """Test user with profile photo URL."""
        photo_url = "https://example.com/photo.jpg"
        user = UserFactory(profile_photo_url=photo_url)
        assert user.profile_photo_url == photo_url

    def test_user_timestamps(self, db):
        """Test that timestamps are set correctly."""
        user = UserFactory()
        
        assert user.created_at is not None
        assert user.updated_at is not None
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)

    def test_user_relationships(self, db):
        """Test user relationships are set up correctly."""
        user = UserFactory()
        
        # Test that relationship attributes exist
        assert hasattr(user, 'customer_jobs')
        assert hasattr(user, 'worker_jobs')
        assert isinstance(user.customer_jobs, list)
        assert isinstance(user.worker_jobs, list)
