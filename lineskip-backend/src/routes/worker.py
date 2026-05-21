from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.extensions import db
from src.models.worker_profile import WorkerProfile
from src.models.job import Job, JobStatus
from src.models.payment import Payment, PaymentStatus
from src.services.tracking_service import TrackingService
from src.utils.responses import success_response, error_response

worker_bp = Blueprint("worker", __name__)


@worker_bp.route("/availability", methods=["POST"])
@jwt_required()
def toggle_availability():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    profile = WorkerProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        return error_response("Worker profile not found", 404)

    is_online = data.get("is_online")
    if is_online is None:
        # Toggle
        profile.is_online = not profile.is_online
    else:
        profile.is_online = bool(is_online)

    db.session.commit()
    return success_response(profile.to_dict())


@worker_bp.route("/location", methods=["POST"])
@jwt_required()
def update_location():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    lat = data.get("lat")
    lng = data.get("lng")

    if lat is None or lng is None:
        return error_response("lat and lng are required")

    result, err = TrackingService.update_worker_location(user_id, lat, lng)
    if err:
        return error_response(err)

    return success_response(result)


@worker_bp.route("/earnings", methods=["GET"])
@jwt_required()
def get_earnings():
    user_id = int(get_jwt_identity())

    completed_jobs = Job.query.filter_by(worker_id=user_id, status=JobStatus.COMPLETED).all()

    total_earned_cents = sum(j.worker_payout_cents for j in completed_jobs)

    # Get pending payouts (captured but not yet paid out to worker)
    captured_payments = Payment.query.filter_by(
        worker_id=user_id, status=PaymentStatus.CAPTURED
    ).all()
    pending_cents = sum(p.subtotal_cents for p in captured_payments)

    # Tips earned
    tips_earned_cents = sum(p.tip_cents for p in captured_payments if p.tip_cents)

    return success_response(
        {
            "total_earned_cents": total_earned_cents,
            "pending_payout_cents": pending_cents,
            "tips_earned_cents": tips_earned_cents,
            "completed_jobs_count": len(completed_jobs),
        }
    )
