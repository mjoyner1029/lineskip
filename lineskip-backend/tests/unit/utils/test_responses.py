"""Unit tests for responses utility module."""

import pytest
from src.utils.responses import success_response, error_response, created_response


@pytest.mark.unit
class TestResponses:
    """Test suite for response utilities."""

    def test_success_response_with_data(self):
        """Test success response with data."""
        data = {"id": 1, "name": "Test"}
        response, status_code = success_response(data)
        
        assert status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        assert json_data["data"] == data

    def test_success_response_with_message(self):
        """Test success response with message."""
        response, status_code = success_response(message="Operation successful")
        
        assert status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        assert json_data["message"] == "Operation successful"

    def test_success_response_with_data_and_message(self):
        """Test success response with both data and message."""
        data = {"count": 5}
        response, status_code = success_response(data, message="Found 5 items")
        
        assert status_code == 200
        json_data = response.get_json()
        assert json_data["success"] is True
        assert json_data["data"]["count"] == 5
        assert json_data["message"] == "Found 5 items"

    def test_error_response_default(self):
        """Test error response with default status."""
        response, status_code = error_response("Something went wrong")
        
        assert status_code == 400
        json_data = response.get_json()
        assert json_data["success"] is False
        assert json_data["message"] == "Something went wrong"

    def test_error_response_custom_status(self):
        """Test error response with custom status code."""
        response, status_code = error_response("Not found", 404)
        
        assert status_code == 404
        json_data = response.get_json()
        assert json_data["success"] is False
        assert json_data["message"] == "Not found"

    def test_error_response_unauthorized(self):
        """Test error response for unauthorized."""
        response, status_code = error_response("Unauthorized", 401)
        
        assert status_code == 401
        json_data = response.get_json()
        assert json_data["success"] is False

    def test_created_response(self):
        """Test created response (201)."""
        data = {"id": 1, "created": True}
        response, status_code = created_response(data)
        
        assert status_code == 201
        json_data = response.get_json()
        assert json_data["success"] is True
        assert json_data["message"] == "Created"
        assert json_data["data"] == data
