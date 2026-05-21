"""Unit tests for validators utility module."""

import pytest
from src.utils.validators import (
    validate_email,
    validate_phone,
    validate_password,
    validate_rating,
    validate_coordinates,
)


@pytest.mark.unit
class TestValidators:
    """Test suite for validation functions."""

    # Email validation tests
    def test_validate_email_valid(self):
        """Test valid email formats."""
        assert validate_email("user@example.com") is True
        assert validate_email("test.user@example.com") is True
        assert validate_email("user+tag@example.co.uk") is True
        assert validate_email("user123@test-domain.org") is True

    def test_validate_email_invalid(self):
        """Test invalid email formats."""
        assert validate_email("invalid") is False
        assert validate_email("@example.com") is False
        assert validate_email("user@") is False
        assert validate_email("user@.com") is False
        assert validate_email("user @example.com") is False
        assert validate_email("") is False

    # Phone validation tests
    def test_validate_phone_valid(self):
        """Test valid phone formats."""
        assert validate_phone("+15551234567") is True
        assert validate_phone("15551234567") is True
        assert validate_phone("(555) 123-4567") is True
        assert validate_phone("555-123-4567") is True

    def test_validate_phone_invalid(self):
        """Test invalid phone formats."""
        assert validate_phone("123") is False
        assert validate_phone("abc") is False
        assert validate_phone("") is False

    def test_validate_phone_minimum_length(self):
        """Test phone must have at least 10 digits."""
        assert validate_phone("1234567890") is True
        assert validate_phone("123456789") is False

    # Password validation tests
    def test_validate_password_valid(self):
        """Test valid passwords."""
        assert validate_password("SecurePass123!") is None
        assert validate_password("12345678") is None

    def test_validate_password_too_short(self):
        """Test password length requirement."""
        result = validate_password("short")
        assert result is not None
        assert "at least 8 characters" in result

    def test_validate_password_minimum_length(self):
        """Test password exactly at minimum length."""
        assert validate_password("12345678") is None
        assert validate_password("1234567") is not None

    # Rating validation tests
    def test_validate_rating_valid(self):
        """Test valid ratings (1-5 stars)."""
        assert validate_rating(1) is True
        assert validate_rating(3) is True
        assert validate_rating(5) is True

    def test_validate_rating_invalid_value(self):
        """Test invalid rating values."""
        assert validate_rating(0) is False
        assert validate_rating(6) is False
        assert validate_rating(-1) is False

    def test_validate_rating_wrong_type(self):
        """Test rating must be integer."""
        assert validate_rating(3.5) is False
        assert validate_rating("5") is False
        assert validate_rating(None) is False

    # Coordinate validation tests
    def test_validate_coordinates_valid(self):
        """Test valid latitude/longitude pairs."""
        assert validate_coordinates(37.7749, -122.4194) is True  # SF
        assert validate_coordinates(0, 0) is True  # Equator/Prime Meridian
        assert validate_coordinates(90, 180) is True  # Max values
        assert validate_coordinates(-90, -180) is True  # Min values

    def test_validate_coordinates_invalid_latitude(self):
        """Test invalid latitude values."""
        assert validate_coordinates(91, 0) is False
        assert validate_coordinates(-91, 0) is False
        assert validate_coordinates(100, 0) is False

    def test_validate_coordinates_invalid_longitude(self):
        """Test invalid longitude values."""
        assert validate_coordinates(0, 181) is False
        assert validate_coordinates(0, -181) is False
        assert validate_coordinates(0, 200) is False

    def test_validate_coordinates_both_invalid(self):
        """Test both coordinates invalid."""
        assert validate_coordinates(100, 200) is False
