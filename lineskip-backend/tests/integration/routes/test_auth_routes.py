"""Integration tests for auth routes."""

import pytest
import json
from src.models.user import User


@pytest.mark.integration
@pytest.mark.auth
class TestAuthRoutes:
    """Test suite for authentication endpoints."""

    def test_register_customer_success(self, client, db):
        """Test successful customer registration."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "John Customer",
                "email": "john@test.com",
                "phone": "+15551234567",
                "password": "SecurePass123!",
                "role": "customer",
            },
        )
        
        assert response.status_code == 201
        json_data = response.get_json()
        assert json_data["success"] is True
        assert "data" in json_data
        data = json_data["data"]
        assert "token" in data
        assert "user" in data
        assert data["user"]["email"] == "john@test.com"
        assert data["user"]["role"] == "customer"

    def test_register_worker_success(self, client, db):
        """Test successful worker registration."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Jane Worker",
                "email": "jane@test.com",
                "phone": "+15559876543",
                "password": "SecurePass123!",
                "role": "worker",
            },
        )
        
        assert response.status_code == 201
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert data["user"]["role"] == "worker"
        
        # Verify worker profile was created
        user = User.query.filter_by(email="jane@test.com").first()
        assert user.worker_profile is not None

    def test_register_missing_fields(self, client, db):
        """Test registration fails with missing fields."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "",
                "email": "test@test.com",
                "password": "SecurePass123!",
            },
        )
        
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_register_invalid_email(self, client, db):
        """Test registration fails with invalid email."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": "invalid-email",
                "phone": "+15551234567",
                "password": "SecurePass123!",
                "role": "customer",
            },
        )
        
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_register_duplicate_email(self, client, db, customer_user):
        """Test registration fails with duplicate email."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Another User",
                "email": customer_user.email,
                "phone": "+15559999999",
                "password": "SecurePass123!",
                "role": "customer",
            },
        )
        
        assert response.status_code == 400
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_register_no_body(self, client, db):
        """Test registration fails without request body."""
        response = client.post("/api/auth/register", content_type="application/json")
        
        # Should return 400 error
        assert response.status_code == 400

    def test_login_success(self, client, db, customer_user):
        """Test successful login."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": customer_user.email,
                "password": "SecurePass123!",
            },
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert "token" in data
        assert "user" in data
        assert data["user"]["id"] == customer_user.id

    def test_login_case_insensitive_email(self, client, db, customer_user):
        """Test login with different email case."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": customer_user.email.upper(),
                "password": "SecurePass123!",
            },
        )
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True

    def test_login_invalid_email(self, client, db):
        """Test login fails with non-existent email."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@test.com",
                "password": "SomePassword123!",
            },
        )
        
        assert response.status_code == 401
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_login_invalid_password(self, client, db, customer_user):
        """Test login fails with wrong password."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": customer_user.email,
                "password": "WrongPassword123!",
            },
        )
        
        assert response.status_code == 401
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_login_missing_fields(self, client, db):
        """Test login fails with missing fields."""
        response = client.post(
            "/api/auth/login",
            json={"email": "test@test.com"},
        )
        
        assert response.status_code == 401
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_login_no_body(self, client, db):
        """Test login fails without request body."""
        response = client.post("/api/auth/login", content_type="application/json")
        
        # Should return 400 error
        assert response.status_code == 400
        json_data = response.get_json()
        if json_data:  # Only check if response has JSON
            assert json_data["success"] is False

    def test_get_me_success(self, client, db, customer_user, auth_headers):
        """Test retrieving current user information."""
        response = client.get("/api/auth/me", headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        data = json_data["data"]
        assert data["id"] == customer_user.id
        assert data["email"] == customer_user.email
        assert data["full_name"] == customer_user.full_name

    def test_get_me_no_token(self, client, db):
        """Test /me fails without token."""
        response = client.get("/api/auth/me")
        
        # JWT errors return 401 with Flask-JWT-Extended's error format
        assert response.status_code == 401

    def test_get_me_invalid_token(self, client, db):
        """Test /me fails with invalid token."""
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid_token"},
        )
        
        # JWT errors return 422 with Flask-JWT-Extended's error format
        assert response.status_code == 422

    def test_logout_success(self, client, db, auth_headers):
        """Test logout endpoint."""
        response = client.post("/api/auth/logout", headers=auth_headers)
        
        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True

    def test_logout_no_token(self, client, db):
        """Test logout fails without token."""
        response = client.post("/api/auth/logout", content_type="application/json")
        
        # JWT errors return 401 with Flask-JWT-Extended's error format
        assert response.status_code == 401

    def test_register_and_login_flow(self, client, db):
        """Test complete registration and login flow."""
        # Register
        register_response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Flow Test User",
                "email": "flow@test.com",
                "phone": "+15558888888",
                "password": "FlowPass123!",
                "role": "customer",
            },
        )
        
        assert register_response.status_code == 201
        register_json = register_response.get_json()
        assert register_json["success"] is True
        register_data = register_json["data"]
        register_token = register_data["token"]
        
        # Use token from registration
        me_response = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {register_token}"},
        )
        
        assert me_response.status_code == 200
        me_json = me_response.get_json()
        assert me_json["success"] is True
        
        # Login with same credentials
        login_response = client.post(
            "/api/auth/login",
            json={
                "email": "flow@test.com",
                "password": "FlowPass123!",
            },
        )
        
        assert login_response.status_code == 200
        login_json = login_response.get_json()
        assert login_json["success"] is True
        login_data = login_json["data"]
        assert "token" in login_data
