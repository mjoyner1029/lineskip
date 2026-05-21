from src.extensions import db
from src.models.user import User
from src.models.worker_profile import WorkerProfile
from src.utils.validators import validate_email, validate_password, validate_phone


class AuthService:
    @staticmethod
    def register(full_name: str, email: str, phone: str, password: str, role: str):
        # Validate inputs
        if not full_name or not email or not phone or not password:
            return None, "All fields are required"

        if not validate_email(email):
            return None, "Invalid email format"

        if not validate_phone(phone):
            return None, "Invalid phone number"

        password_error = validate_password(password)
        if password_error:
            return None, password_error

        if role not in ("customer", "worker", "both"):
            return None, "Role must be customer, worker, or both"

        # Check existing user
        if User.query.filter_by(email=email.lower()).first():
            return None, "Email already registered"

        if User.query.filter_by(phone=phone).first():
            return None, "Phone number already registered"

        # Create user
        user = User(
            full_name=full_name,
            email=email.lower(),
            phone=phone,
            role=role,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        # Create worker profile if role is worker or both
        if role in ("worker", "both"):
            profile = WorkerProfile(user_id=user.id)
            db.session.add(profile)

        db.session.commit()
        return user, None

    @staticmethod
    def login(email: str, password: str):
        if not email or not password:
            return None, "Email and password are required"

        user = User.query.filter_by(email=email.lower()).first()
        if not user or not user.check_password(password):
            return None, "Invalid email or password"

        if not user.is_active:
            return None, "Account is deactivated"

        return user, None
