# Testing Guide for LineSkip Backend

> **Comprehensive test infrastructure with 90%+ coverage target**

## Table of Contents

- [Quick Start](#quick-start)
- [Test Structure](#test-structure)
- [Running Tests](#running-tests)
- [Writing Tests](#writing-tests)
- [Fixtures and Factories](#fixtures-and-factories)
- [Coverage Reports](#coverage-reports)
- [Best Practices](#best-practices)
- [Continuous Integration](#continuous-integration)

## Quick Start

### Installation

```bash
# Install production dependencies
pip install -r requirements.txt

# Install development dependencies (includes test tools)
pip install -r requirements-dev.txt
```

### Run All Tests

```bash
# Run entire test suite with coverage
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/unit/models/test_user.py

# Run specific test
pytest tests/unit/models/test_user.py::TestUserModel::test_create_user
```

## Test Structure

```
tests/
├── conftest.py                 # Shared fixtures and test configuration
├── factories.py                # Factory Boy factories for test data
│
├── unit/                       # Unit tests (isolated component testing)
│   ├── models/
│   │   ├── test_user.py
│   │   ├── test_job.py
│   │   └── ...
│   ├── services/
│   │   ├── test_auth_service.py
│   │   ├── test_job_service.py
│   │   ├── test_pricing_service.py
│   │   └── ...
│   └── utils/
│       ├── test_validators.py
│       └── test_geo.py
│
└── integration/                # Integration tests (API endpoint testing)
    └── routes/
        ├── test_auth_routes.py
        ├── test_jobs_routes.py
        └── test_other_routes.py
```

## Running Tests

### Basic Commands

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html

# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Run tests matching a pattern
pytest -k "test_pricing"

# Run with specific markers
pytest -m "pricing and unit"
```

### Test Markers

Tests are organized with markers for selective execution:

- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.auth` - Authentication related tests
- `@pytest.mark.pricing` - Pricing engine tests
- `@pytest.mark.geo` - Geolocation tests
- `@pytest.mark.slow` - Slower running tests

Example:
```bash
# Run only pricing tests
pytest -m pricing

# Run all unit tests except slow ones
pytest -m "unit and not slow"
```

### Verbose Output

```bash
# Show test names and status
pytest -v

# Show print statements (useful for debugging)
pytest -s

# Show local variables on failure
pytest -l

# Stop on first failure
pytest -x

# Enter debugger on failure
pytest --pdb
```

## Writing Tests

### Unit Test Example

```python
import pytest
from src.models.user import User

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
        assert user.email == "test@example.com"
```

### Integration Test Example

```python
import pytest

@pytest.mark.integration
class TestAuthRoutes:
    """Test suite for authentication endpoints."""

    def test_register_success(self, client, db):
        """Test successful user registration."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "John Doe",
                "email": "john@test.com",
                "phone": "+15551234567",
                "password": "SecurePass123!",
                "role": "customer",
            },
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert "token" in data
        assert data["user"]["email"] == "john@test.com"
```

## Fixtures and Factories

### Common Fixtures (from conftest.py)

```python
def test_with_authenticated_user(client, customer_user, auth_headers):
    """Test using pre-authenticated customer."""
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
```

Available fixtures:
- `app` - Flask app instance
- `db` - Database session (auto-cleanup)
- `client` - Test client for making requests
- `customer_user` - Customer user instance
- `worker_user` - Worker user with profile
- `both_user` - User with both roles
- `auth_headers` - Auth headers for customer
- `worker_auth_headers` - Auth headers for worker
- `open_job` - Open job fixture
- `accepted_job` - Accepted job fixture
- `completed_job` - Completed job fixture
- `mock_stripe` - Mocked Stripe API
- `mock_s3` - Mocked AWS S3
- `mock_notifications` - Mocked notifications

### Using Factories

```python
from tests.factories import UserFactory, JobFactory, PaymentFactory

def test_with_factory(db):
    """Test using factories for flexible data creation."""
    # Create user with defaults
    user = UserFactory()
    
    # Create user with custom attributes
    customer = UserFactory(
        full_name="Jane Doe",
        email="jane@example.com",
        role="customer"
    )
    
    # Create related objects
    job = JobFactory(customer=customer)
    payment = PaymentFactory(job=job)
```

## Coverage Reports

### Generate Coverage Report

```bash
# Run tests and generate HTML coverage report
pytest --cov=src --cov-report=html

# Open coverage report in browser
open htmlcov/index.html
```

### Coverage Goals

- **Overall Target**: 90% coverage minimum
- **Critical Components**: 95%+ coverage
  - Models
  - Services (especially pricing, auth, job)
  - Validators
  - Geo utilities

### Viewing Coverage

```bash
# Terminal report
pytest --cov=src --cov-report=term-missing

# HTML report (most detailed)
pytest --cov=src --cov-report=html
open htmlcov/index.html

# XML report (for CI/CD)
pytest --cov=src --cov-report=xml
```

## Best Practices

### 1. Test Naming

- **Test files**: `test_<module>.py`
- **Test classes**: `Test<Component>`
- **Test methods**: `test_<behavior>_<expected_outcome>`

```python
# Good
def test_login_with_valid_credentials_returns_token(self, client, db):
    pass

# Better (concise but clear)
def test_login_success(self, client, db):
    """Test successful login returns token."""
    pass
```

### 2. Arrange-Act-Assert Pattern

```python
def test_create_job(self, db, customer_user):
    # Arrange - Set up test data
    job_data = {
        "place_name": "Test Place",
        "address": "123 Test St",
        "lat": 37.7749,
        "lng": -122.4194,
    }
    
    # Act - Perform the action
    job, error = JobService.create_job(customer_user.id, job_data)
    
    # Assert - Verify the outcome
    assert error is None
    assert job is not None
    assert job.customer_id == customer_user.id
```

### 3. Use Descriptive Assertions

```python
# Bad
assert x

# Good
assert user.is_active is True
assert response.status_code == 201
assert "error" not in data
```

### 4. Test Edge Cases

```python
def test_accept_job_already_accepted(self, db):
    """Test accepting already accepted job fails."""
    job = AcceptedJobFactory()
    worker = WorkerUserFactory()
    
    result, error = JobService.accept_job(job.id, worker.id)
    
    assert result is None
    assert error == "Job is no longer available"
```

### 5. Mock External Services

```python
def test_create_job_with_payment(self, client, auth_headers, mock_stripe, mock_notifications):
    """Test mocking external services."""
    response = client.post(
        "/api/jobs",
        headers=auth_headers,
        json=sample_job_data,
    )
    
    assert response.status_code == 201
    # Stripe and notifications are mocked, won't make real API calls
```

### 6. Isolate Tests

- Each test should be independent
- Use database fixtures that auto-rollback
- Don't rely on test execution order
- Clean up any created resources

## Continuous Integration

### GitHub Actions Workflow

Tests run automatically on:
- Every push to `main` or `develop`
- Every pull request
- Nightly on a schedule

See `.github/workflows/test.yml` for configuration.

### Pre-commit Hooks

Install pre-commit hooks to run tests before commits:

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Troubleshooting

### Common Issues

**Import errors**
```bash
# Make sure you're in the virtual environment
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt -r requirements-dev.txt
```

**Database errors**
```bash
# Tests use in-memory SQLite, no setup needed
# If you see database errors, check your test fixtures
```

**Coverage too low**
```bash
# See what's missing
pytest --cov=src --cov-report=term-missing

# Focus on untested modules
pytest tests/unit/services/test_pricing_service.py --cov=src.services.pricing_service
```

## Additional Resources

- [pytest documentation](https://docs.pytest.org/)
- [Factory Boy documentation](https://factoryboy.readthedocs.io/)
- [pytest-flask documentation](https://pytest-flask.readthedocs.io/)
- [Coverage.py documentation](https://coverage.readthedocs.io/)

## Questions?

For questions or issues with tests, please:
1. Check this documentation
2. Review existing test examples in the codebase
3. Ask in team Slack channel
4. Create an issue in the repository
