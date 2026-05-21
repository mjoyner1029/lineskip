import os
from dotenv import load_dotenv  
from pathlib import Path

load_dotenv()

# Get the base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours

    # Use absolute path for SQLite database
    db_path = os.getenv("DATABASE_URL")
    if db_path and db_path.startswith("sqlite:///"):
        # Convert relative path to absolute
        db_file = db_path.replace("sqlite:///", "")
        if not os.path.isabs(db_file):
            db_file = os.path.join(BASE_DIR, db_file)
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_file}"
    else:
        SQLALCHEMY_DATABASE_URI = db_path or f"sqlite:///{BASE_DIR}/lineskip.db"
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
    STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")

    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    AWS_S3_BUCKET = os.getenv("AWS_S3_BUCKET", "lineskip-uploads")
    AWS_REGION = os.getenv("AWS_REGION", "us-west-2")

    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Geo settings
    MAX_CHECKIN_RADIUS_METERS = 200
    MAX_NEARBY_RADIUS_KM = 25

    # ---- Dynamic pricing rules ----

    # Base rate in cents by line type (MVP: overpay supply for liquidity)
    PRICING_BASE_RATES = {
        "dmv": 2500,  # $25 – government offices, long waits
        "restaurant": 2000,  # $20 – brunch spots, popular eateries
        "event": 3000,  # $30 – concerts, sports, drops
        "retail": 2000,  # $20 – store releases, sales
        "other": 2000,  # $20 – general
    }

    # Wait-time surcharge — smooth linear curve (first match wins)
    PRICING_WAIT_SURCHARGE = [
        {"up_to_minutes": 15, "surcharge_cents": 0},
        {"up_to_minutes": 30, "surcharge_cents": 500},
        {"up_to_minutes": 45, "surcharge_cents": 1000},
        {"up_to_minutes": 60, "surcharge_cents": 1500},
        {"up_to_minutes": 90, "surcharge_cents": 2500},
        {"up_to_minutes": 120, "surcharge_cents": 3500},
        {"up_to_minutes": 9999, "surcharge_cents": 4500},  # 2h+
    ]

    # Distance / travel incentive (miles from worker to job)
    PRICING_DISTANCE_TIERS = [
        {"up_to_miles": 0.5, "bonus_cents": 0},
        {"up_to_miles": 1.0, "bonus_cents": 300},
        {"up_to_miles": 2.0, "bonus_cents": 500},
        {"up_to_miles": 5.0, "bonus_cents": 800},
        {"up_to_miles": 9999, "bonus_cents": 1200},  # 5+ mi
    ]

    # Speed Priority boost (customer opt-in)
    PRICING_PRIORITY_BOOST_CENTS = 800  # +$8 added to worker payout

    # Time-of-day multipliers (hour ranges, UTC)
    PRICING_TIME_OF_DAY = [
        {"start_hour": 6, "end_hour": 9, "multiplier": 1.10, "label": "Early morning"},
        {"start_hour": 9, "end_hour": 16, "multiplier": 1.00, "label": "Standard"},
        {"start_hour": 16, "end_hour": 19, "multiplier": 1.25, "label": "Rush hour"},
        {"start_hour": 19, "end_hour": 22, "multiplier": 1.10, "label": "Evening"},
        {"start_hour": 22, "end_hour": 24, "multiplier": 1.50, "label": "Late night"},
        {"start_hour": 0, "end_hour": 6, "multiplier": 1.50, "label": "Late night"},
    ]

    PRICING_WEEKEND_MULTIPLIER = 1.10  # +10 % on Sat/Sun
    PRICING_MAX_MULTIPLIER = 1.70  # cap to prevent sticker shock
    PRICING_MIN_PAYOUT_CENTS = 1500  # $15 floor (workers must feel it's worth it)
    PRICING_MAX_PAYOUT_CENTS = 20000  # $200 ceiling

    # Platform service fee (percentage of worker payout)
    PRICING_PLATFORM_FEE_RATE = 0.15  # 15 %
    PRICING_PLATFORM_FEE_MIN_CENTS = 400  # $4 min
    PRICING_PLATFORM_FEE_MAX_CENTS = 2500  # $25 max


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    """Testing configuration with in-memory database and disabled external services."""

    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False

    # Use test keys for external services
    STRIPE_SECRET_KEY = "sk_test_testing"
    STRIPE_WEBHOOK_SECRET = "whsec_test_testing"
    AWS_ACCESS_KEY_ID = "test-aws-key"
    AWS_SECRET_ACCESS_KEY = "test-aws-secret"
    AWS_S3_BUCKET = "test-bucket"

    # Disable Redis for tests
    REDIS_URL = None


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
