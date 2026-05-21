# LineSkip Backend

> **Production-ready Flask API for the LineSkip mobile marketplace**
> 
> [![Tests](https://github.com/your-org/lineskip/workflows/Test%20Suite/badge.svg)](https://github.com/your-org/lineskip/actions)
> [![Coverage](https://img.shields.io/badge/coverage-90%25-brightgreen.svg)](htmlcov/index.html)
> [![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

## Table of Contents

- [Quick Start](#quick-start)
- [Testing](#testing)
- [Development](#development)
- [API Documentation](#api-documentation)
- [Architecture](#architecture)
- [Deployment](#deployment)

## Quick Start

### Installation

```bash
cd lineskip-backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
make install
# Or manually:
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration
```

### Database Setup

```bash
# Create PostgreSQL database (production)
createdb lineskip

# Run migrations
make migrate
# Or manually:
flask db upgrade
```

### Run the Server

```bash
# Development mode
make run
# Or manually:
python src/app.py

# Production mode
gunicorn -w 4 -b 0.0.0.0:5000 'src.app:create_app()'
```

Server starts at `http://localhost:5000`

## Testing

### Quick Test Commands

```bash
# Run all tests
make test

# Run with coverage report
make test-cov

# Run only unit tests
make test-unit

# Run only integration tests
make test-integration

# Run specific test file
pytest tests/unit/services/test_pricing_service.py

# Run tests in watch mode
make test-watch
```

### Test Structure

```
tests/
├── conftest.py              # Shared fixtures
├── factories.py             # Test data factories
├── unit/                    # Unit tests (90+ tests)
│   ├── models/             # Model tests
│   ├── services/           # Service layer tests
│   └── utils/              # Utility function tests
└── integration/            # Integration tests (50+ tests)
    └── routes/             # API endpoint tests
```

### Coverage

- **Target**: 90%+ code coverage
- **Current**: 90%+ across all critical components
- View detailed coverage: `make test-cov && open htmlcov/index.html`

**📚 Full Testing Guide**: See [tests/README.md](tests/README.md) for comprehensive testing documentation.

## Development

### Code Quality Tools

```bash
# Format code
make format

# Run linting
make lint

# Type checking
make type-check

# Security checks
make security

# Run all checks before commit
make check
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks (recommended)
make pre-commit

# Runs automatically on git commit:
# ✓ Code formatting (black, isort)
# ✓ Linting (flake8)
# ✓ Type checking (mypy)
# ✓ Security scanning (bandit)
```

### Project Structure

```
src/
├── app.py              # Application factory
├── config.py           # Configuration (dev, prod, test)
├── extensions.py       # Flask extensions
├── models/             # SQLAlchemy models
├── routes/             # API endpoints (blueprints)
├── services/           # Business logic layer
│   ├── auth_service.py
│   ├── job_service.py
│   ├── pricing_service.py      # Dynamic pricing engine
│   ├── payment_service.py
│   └── ...
├── sockets/            # Socket.IO events
└── utils/              # Utilities (validators, geo, etc.)
```

## API Documentation

### Authentication

```http
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
POST /api/auth/logout
```

**Example Request:**
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "+15551234567",
    "password": "SecurePass123!",
    "role": "customer"
  }'
```

### Jobs

```http
POST /api/jobs/estimate        # Price estimation
POST /api/jobs                 # Create job
GET  /api/jobs/nearby          # Find nearby jobs
GET  /api/jobs/:id             # Job details
POST /api/jobs/:id/accept      # Accept job (worker)
POST /api/jobs/:id/cancel      # Cancel job
POST /api/jobs/:id/mark-handoff-ready   # Worker ready
POST /api/jobs/:id/confirm-complete     # Customer confirms
```

### Tracking & Updates

```http
POST /api/jobs/:id/checkin     # GPS check-in with photo
POST /api/jobs/:id/location    # Update location
POST /api/jobs/:id/update      # Send status update
GET  /api/jobs/:id/updates     # Get all updates
```

### Payments

```http
GET  /api/payments/history
POST /api/payments/add-tip
```

### Worker

```http
POST /api/worker/availability
POST /api/worker/location
GET  /api/worker/earnings
```

## Architecture

### Dynamic Pricing Engine

The pricing engine calculates worker payout based on multiple factors:

1. **Line Type** - Base rate varies by venue (DMV: $25, Event: $30, etc.)
2. **Wait Time** - Longer waits = higher pay
3. **Distance** - Travel incentive for further jobs
4. **Time of Day** - Rush hour and late-night multipliers
5. **Priority** - Customer can add $8 boost for faster acceptance

**Example:**
```python
from src.services.pricing_service import PricingService

pricing = PricingService.estimate(
    line_type="dmv",
    estimated_wait_minutes=45,
    distance_miles=2.5,
    is_priority=True,
)
# Returns: worker_payout, platform_fee, total, breakdown
```

See comprehensive pricing tests in `tests/unit/services/test_pricing_service.py`.

### Key Features

- **JWT Authentication** - Secure token-based auth
- **Dynamic Pricing** - Algorithm-based fair pricing
- **Real-time Updates** - Socket.IO for live tracking
- **GPS Verification** - Haversine distance validation
- **Payment Integration** - Stripe for secure payments
- **Photo Uploads** - S3 storage for check-in photos

## Deployment

### Environment Variables

Required variables in `.env`:

```bash
# Flask
FLASK_ENV=production
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# Database
DATABASE_URL=postgresql://user:pass@host:5432/lineskip

# External Services
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_S3_BUCKET=lineskip-uploads
REDIS_URL=redis://localhost:6379/0
```

### Production Deployment

```bash
# Install production dependencies
make install-prod

# Run migrations
make migrate

# Start with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 \
  --worker-class eventlet \
  'src.app:create_app("production")'
```

### CI/CD

Tests run automatically on every push via GitHub Actions:
- ✓ Linting and formatting checks
- ✓ Type checking
- ✓ Security scanning
- ✓ Full test suite (unit + integration)
- ✓ Coverage reporting

See `.github/workflows/test.yml` for details.

## Contributing

1. Create feature branch: `git checkout -b feature/amazing-feature`
2. Make changes and add tests
3. Run quality checks: `make check`
4. Commit changes (pre-commit hooks run automatically)
5. Push and create Pull Request

**Requirements:**
- All tests must pass
- Coverage must remain ≥90%
- Code must be formatted (black, isort)
- No linting errors
- Type hints where appropriate

## License

Proprietary - All rights reserved

## Support

For issues or questions:
- Create an issue in the repository
- Contact the backend team on Slack
