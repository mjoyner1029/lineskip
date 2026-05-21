"""Unit tests for AuthService."""

import pytest
from src.services.auth_service import AuthService
from src.models.user import User
from tests.factories import UserFactory


@pytest.mark.unit
@pytest.mark.auth
class TestAuthService:
    """Test suite for AuthService."""

    def test_register_customer_success(self, db):
        """Test successful customer registration."""
        user, error = AuthService.register(
            full_name="John Customer",
            email="john@test.com",
            phone="+15551234567",
            password="SecurePass123!",
            role="customer",
        )
        
        assert error is None
        assert user is not None
        assert user.id is not None
        assert user.full_name == "John Customer"
        assert user.email == "john@test.com"
        assert user.phone == "+15551234567"
        assert user.role == "customer"
        assert user.check_password("SecurePass123!")

    def test_register_worker_success(self, db):
        """Test successful worker registration creates profile."""
        user, error = AuthService.register(
            full_name="Jane Worker",
            email="jane@test.com",
            phone="+15559876543",
            password="SecurePass123!",
            role="worker",
        )
        
        assert error is None
        assert user is not None
        assert user.role == "worker"
        assert user.worker_profile is not None

    def test_register_both_role_success(self, db):
        """Test successful registration with both role."""
        user, error = AuthService.register(
            full_name="Alex Both",
            email="alex@test.com",
            phone="+15555555555",
            password="SecurePass123!",
            role="both",
        )
        
        assert error is None
        assert user is not None
        assert user.role == "both"
        assert user.worker_profile is not None

    def test_register_missing_fields(self, db):
        """Test registration fails with missing fields."""
        user, error = AuthService.register(
            full_name="",
            email="test@test.com",
            phone="+15551234567",
            password="SecurePass123!",
            role="customer",
        )
        
        assert user is None
        assert error == "All fields are required"

    def test_register_invalid_email(self, db):
        """Test registration fails with invalid email."""
        user, error = AuthService.register(
            full_name="Test User",
            email="invalid-email",
            phone="+15551234567",
            password="SecurePass123!",
            role="customer",
        )
        
        assert user is None
        assert error == "Invalid email format"

    def test_register_invalid_phone(self, db):
        """Test registration fails with invalid phone."""
        user, error = AuthService.register(
            full_name="Test User",
            email="test@test.com",
            phone="123",
            password="SecurePass123!",
            role="customer",
        )
        
        assert user is None
        assert error == "Invalid phone number"

    def test_register_weak_password(self, db):
        """Test registration fails with weak password."""
        user, error = AuthService.register(
            full_name="Test User",
            email="test@test.com",
            phone="+15551234567",
            password="weak",
            role="customer",
        )
        
        assert user is None
        assert "Password must be at least 8 characters" in error

    def test_register_invalid_role(self, db):
        """Test registration fails with invalid role."""
        user, error = AuthService.register(
            full_name="Test User",
            email="test@test.com",
            phone="+15551234567",
            password="SecurePass123!",
            role="invalid",
        )
        
        assert user is None
        assert error == "Role must be customer, worker, or both"

    def test_register_duplicate_email(self, db):
        """Test registration fails with duplicate email."""
        email = "duplicate@test.com"
        UserFactory(email=email)
        
        user, error = AuthService.register(
            full_name="Test User",
            email=email,
            phone="+15551111111",
            password="SecurePass123!",
            role="customer",
        )
        
        assert user is None
        assert error == "Email already registered"

    def test_register_duplicate_phone(self, db):
        """Test registration fails with duplicate phone."""
        phone = "+15551111111"
        UserFactory(phone=phone)
        
        user, error = AuthService.register(
            full_name="Test User",
            email="unique@test.com",
            phone=phone,
            password="SecurePass123!",
            role="customer",
        )
        
        assert user is None
        assert error == "Phone number already registered"

    def test_register_email_case_insensitive(self, db):
        """Test email is stored lowercase."""
        user, error = AuthService.register(
            full_name="Test User",
            email="Test@Example.COM",
            phone="+15551234567",
            password="SecurePass123!",
            role="customer",
        )
        
        assert error is None
        assert user.email == "test@example.com"

    def test_login_success(self, db):
        """Test successful login."""
        # Create user first
        created_user, _ = AuthService.register(
            full_name="Test User",
            email="test@test.com",
            phone="+15551234567",
            password="SecurePass123!",
            role="customer",
        )
        
        # Now login
        user, error = AuthService.login(
            email="test@test.com",
            password="SecurePass123!",
        )
        
        assert error is None
        assert user is not None
        assert user.id == created_user.id
        assert user.email == "test@test.com"

    def test_login_case_insensitive_email(self, db):
        """Test login with different email case."""
        AuthService.register(
            full_name="Test User",
            email="test@test.com",
            phone="+15551234567",
            password="SecurePass123!",
            role="customer",
        )
        
        user, error = AuthService.login(
            email="TEST@TEST.COM",
            password="SecurePass123!",
        )
        
        assert error is None
        assert user is not None

    def test_login_missing_email(self, db):
        """Test login fails with missing email."""
        user, error = AuthService.login(email="", password="SecurePass123!")
        
        assert user is None
        assert error == "Email and password are required"

    def test_login_missing_password(self, db):
        """Test login fails with missing password."""
        user, error = AuthService.login(email="test@test.com", password="")
        
        assert user is None
        assert error == "Email and password are required"

    def test_login_invalid_email(self, db):
        """Test login fails with non-existent email."""
        user, error = AuthService.login(
            email="nonexistent@test.com",
            password="SecurePass123!",
        )
        
        assert user is None
        assert error == "Invalid email or password"

    def test_login_invalid_password(self, db):
        """Test login fails with wrong password."""
        AuthService.register(
            full_name="Test User",
            email="test@test.com",
            phone="+15551234567",
            password="CorrectPass123!",
            role="customer",
        )
        
        user, error = AuthService.login(
            email="test@test.com",
            password="WrongPass123!",
        )
        
        assert user is None
        assert error == "Invalid email or password"

    def test_login_inactive_user(self, db):
        """Test login fails for inactive user."""
        created_user, _ = AuthService.register(
            full_name="Test User",
            email="test@test.com",
            phone="+15551234567",
            password="SecurePass123!",
            role="customer",
        )
        
        # Deactivate user
        created_user.is_active = False
        db.session.commit()
        
        user, error = AuthService.login(
            email="test@test.com",
            password="SecurePass123!",
        )
        
        assert user is None
        assert error == "Account is deactivated"
