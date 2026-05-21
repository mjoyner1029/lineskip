# Import all models so Flask-Migrate can discover them
from src.models.user import User  # noqa: F401
from src.models.worker_profile import WorkerProfile  # noqa: F401
from src.models.job import Job  # noqa: F401
from src.models.job_update import JobUpdate  # noqa: F401
from src.models.payment import Payment  # noqa: F401
from src.models.rating import Rating  # noqa: F401
