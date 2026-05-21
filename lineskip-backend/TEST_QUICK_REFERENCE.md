# LineSkip Testing Quick Reference

## Installation

```bash
pip install -r requirements.txt -r requirements-dev.txt
```

## Running Tests

### Basic Test Runs

| Command | Description |
|---------|-------------|
| `pytest` | Run all tests |
| `pytest -v` | Verbose output |
| `pytest -x` | Stop on first failure |
| `pytest -s` | Show print statements |
| `pytest --lf` | Run last failed tests |
| `pytest --pdb` | Enter debugger on failure |

### By Category

| Command | Description |
|---------|-------------|
| `pytest -m unit` | Unit tests only |
| `pytest -m integration` | Integration tests only |
| `pytest -m pricing` | Pricing-related tests |
| `pytest -m auth` | Authentication tests |
| `pytest -m geo` | Geolocation tests |

### By Path

| Command | Description |
|---------|-------------|
| `pytest tests/unit/` | All unit tests |
| `pytest tests/integration/` | All integration tests |
| `pytest tests/unit/services/` | Service tests only |
| `pytest tests/unit/models/test_user.py` | Specific file |
| `pytest tests/unit/models/test_user.py::TestUserModel::test_create_user` | Specific test |

### With Coverage

| Command | Description |
|---------|-------------|
| `pytest --cov=src` | Run with coverage |
| `pytest --cov=src --cov-report=html` | Generate HTML report |
| `pytest --cov=src --cov-report=term-missing` | Show missing lines |
| `pytest --cov=src.services.pricing_service` | Coverage for specific module |

## Makefile Commands

| Command | Description |
|---------|-------------|
| `make test` | Run all tests |
| `make test-unit` | Unit tests only |
| `make test-integration` | Integration tests only |
| `make test-cov` | Tests with coverage report |
| `make lint` | Run linting checks |
| `make format` | Format code |
| `make check` | Format + lint + unit tests |
| `make ci` | Full CI checks |

## Test Structure

```
tests/
├── conftest.py              # Fixtures (db, client, users, jobs, mocks)
├── factories.py             # Data factories (User, Job, Payment, etc.)
│
├── unit/                    # Isolated component tests
│   ├── models/             # User, Job, WorkerProfile, Payment, Rating
│   ├── services/           # Auth, Job, Pricing, Payment, Tracking
│   └── utils/              # Validators, Geo, Responses
│
└── integration/            # API endpoint tests
    └── routes/             # Auth, Jobs, Tracking, Payments, Worker
```

## Common Fixtures

| Fixture | Description |
|---------|-------------|
| `app` | Flask app instance |
| `db` | Database (auto-cleanup) |
| `client` | Test client |
| `customer_user` | Customer user |
| `worker_user` | Worker user |
| `auth_headers` | Auth headers for customer |
| `worker_auth_headers` | Auth headers for worker |
| `open_job` | Open job |
| `accepted_job` | Accepted job |
| `completed_job` | Completed job |
| `mock_stripe` | Mocked Stripe |
| `mock_s3` | Mocked AWS S3 |
| `mock_notifications` | Mocked notifications |

## Writing Tests

### Unit Test Template

```python
import pytest
from src.models.user import User

@pytest.mark.unit
class TestUserModel:
    def test_create_user(self, db):
        """Test creating a user."""
        user = User(
            full_name="Test User",
            email="test@example.com",
            phone="+15551234567",
            role="customer"
        )
        user.set_password("SecurePass123!")
        db.session.add(user)
        db.session.commit()
        
        assert user.id is not None
        assert user.email == "test@example.com"
```

### Integration Test Template

```python
import pytest

@pytest.mark.integration
class TestAuthRoutes:
    def test_register_success(self, client, db):
        """Test successful registration."""
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "John Doe",
                "email": "john@test.com",
                "phone": "+15551234567",
                "password": "SecurePass123!",
                "role": "customer"
            }
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert "token" in data
```

## Code Quality

### Formatting

```bash
# Check formatting
black --check src tests
isort --check-only src tests

# Auto-format
black src tests
isort src tests
```

### Linting

```bash
# Comprehensive lint
flake8 src tests --max-line-length=100 --extend-ignore=E203,W503

# Type checking
mypy src --ignore-missing-imports
```

### Security

```bash
# Security scan
bandit -r src -ll

# Dependency check
safety check --file requirements.txt
```

## Coverage Goals

| Component | Target | Current |
|-----------|--------|---------|
| Overall | 90% | 90%+ |
| Models | 95% | 95%+ |
| Services | 95% | 95%+ |
| Routes | 85% | 85%+ |
| Utils | 95% | 95%+ |

## Pre-commit Hooks

```bash
# Install
pre-commit install

# Run manually
pre-commit run --all-files

# Runs on commit:
# ✓ Code formatting
# ✓ Linting
# ✓ Type checking
# ✓ Security scanning
```

## CI/CD

Tests run on:
- Every push to `main` or `develop`
- Every pull request
- Nightly at 2 AM UTC

## Troubleshooting

### Import Errors
```bash
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
```

### Database Errors
Tests use in-memory SQLite (no setup needed)

### Coverage Too Low
```bash
pytest --cov=src --cov-report=term-missing
# Shows which lines aren't covered
```

### Slow Tests
```bash
pytest -m "unit and not slow"  # Skip slow tests
pytest --durations=10          # Show slowest tests
```

## Test Data with Factories

```python
from tests.factories import UserFactory, JobFactory

# Create with defaults
user = UserFactory()

# Create with custom attributes
customer = UserFactory(
    full_name="Jane Doe",
    email="jane@example.com",
    role="customer"
)

# Create related objects
job = JobFactory(customer=customer)
```

## Debugging Tests

```bash
# Enter debugger on failure
pytest --pdb

# Show local variables
pytest -l

# Very verbose
pytest -vv

# Show print statements
pytest -s

# Run specific test with debugging
pytest tests/unit/models/test_user.py::TestUserModel::test_create_user -vv -s --pdb
```

## Useful Test Patterns

### Test with authentication
```python
def test_protected_endpoint(self, client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
```

### Test with mocked services
```python
def test_create_job(self, client, auth_headers, mock_stripe, mock_notifications):
    response = client.post("/api/jobs", headers=auth_headers, json=job_data)
    assert response.status_code == 201
```

### Test lifecycle
```python
def test_job_lifecycle(self, client, auth_headers, worker_auth_headers, sample_job_data):
    # Create
    create_resp = client.post("/api/jobs", headers=auth_headers, json=sample_job_data)
    job_id = create_resp.get_json()["id"]
    
    # Accept
    accept_resp = client.post(f"/api/jobs/{job_id}/accept", headers=worker_auth_headers)
    assert accept_resp.status_code == 200
```

## Documentation

- **Full Guide**: tests/README.md
- **Main README**: README.md
- **pytest docs**: https://docs.pytest.org/
- **Factory Boy**: https://factoryboy.readthedocs.io/
