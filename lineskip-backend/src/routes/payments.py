from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.services.payment_service import PaymentService
from src.utils.responses import success_response, error_response

payments_bp = Blueprint("payments", __name__)


@payments_bp.route("/history", methods=["GET"])
@jwt_required()
def payment_history():
    user_id = int(get_jwt_identity())
    role = request.args.get("role", "customer")
    payments = PaymentService.get_payment_history(user_id, role)
    return success_response([p.to_dict() for p in payments])


@payments_bp.route("/add-tip", methods=["POST"])
@jwt_required()
def add_tip():
    data = request.get_json() or {}
    job_id = data.get("job_id")
    tip_cents = data.get("tip_cents", 0)

    if not job_id:
        return error_response("job_id is required")

    payment, err = PaymentService.add_tip(job_id, tip_cents)
    if err:
        return error_response(err)

    return success_response(payment.to_dict())
