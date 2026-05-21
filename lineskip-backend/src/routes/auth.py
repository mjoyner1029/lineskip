from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from src.services.auth_service import AuthService
from src.models.user import User
from src.utils.responses import success_response, error_response, created_response

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return error_response("Request body is required")

    user, err = AuthService.register(
        full_name=data.get("full_name", "").strip(),
        email=data.get("email", "").strip(),
        phone=data.get("phone", "").strip(),
        password=data.get("password", ""),
        role=data.get("role", "customer"),
    )

    if err:
        return error_response(err)

    token = create_access_token(identity=str(user.id))
    return created_response({"token": token, "user": user.to_dict()})


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return error_response("Request body is required")

    user, err = AuthService.login(
        email=data.get("email", "").strip(),
        password=data.get("password", ""),
    )

    if err:
        return error_response(err, 401)

    token = create_access_token(identity=str(user.id))
    return success_response({"token": token, "user": user.to_dict()})


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return error_response("User not found", 404)
    return success_response(user.to_dict())


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    # For JWT, logout is handled client-side by discarding the token.
    # In production, add token blocklist via Redis.
    return success_response(message="Logged out")
