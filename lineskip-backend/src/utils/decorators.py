from functools import wraps
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from src.models.user import User
from src.utils.responses import error_response


def require_role(*roles):
    """Decorator to restrict endpoint access to specific roles."""

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user_id = int(get_jwt_identity())
            user = User.query.get(user_id)
            if not user:
                return error_response("User not found", 404)
            if user.role not in roles and "both" not in [user.role] and user.role != "both":
                # Allow "both" to access either side
                if "both" not in roles:
                    return error_response("Unauthorized role", 403)
            return f(*args, **kwargs)

        return wrapper

    return decorator


def get_current_user():
    """Get the current authenticated user from JWT."""
    user_id = int(get_jwt_identity())
    return User.query.get(user_id)
