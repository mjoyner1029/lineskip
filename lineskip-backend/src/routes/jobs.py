from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.services.job_service import JobService
from src.services.payment_service import PaymentService
from src.services.pricing_service import PricingService
from src.services.notification_service import NotificationService
from src.models.job import Job
from src.models.user import User
from src.utils.responses import success_response, error_response, created_response

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.route("/estimate", methods=["POST"])
@jwt_required()
def estimate_price():
    """Return a price estimate for the given job parameters."""
    data = request.get_json()
    if not data:
        return error_response("Request body is required")

    line_type = data.get("line_type", "other")
    wait_minutes = data.get("estimated_wait_minutes", 30)
    distance_miles = data.get("distance_miles", 0.0)
    is_priority = data.get("is_priority", False)

    pricing = PricingService.estimate(
        line_type,
        wait_minutes,
        distance_miles=distance_miles,
        is_priority=is_priority,
    )
    return success_response(pricing)


@jobs_bp.route("", methods=["POST"])
@jwt_required()
def create_job():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    if not data:
        return error_response("Request body is required")

    required_fields = ["place_name", "address", "lat", "lng"]
    for field in required_fields:
        if field not in data:
            return error_response(f"{field} is required")

    job, err = JobService.create_job(user_id, data)
    if err:
        return error_response(err)

    # Authorize payment hold
    payment, pay_err = PaymentService.authorize_job_payment(job)
    if pay_err:
        return error_response(f"Payment authorization failed: {pay_err}")

    # Send notification to customer
    NotificationService.notify_request_live(user_id, job.id)

    return created_response(job.to_dict(include_customer=True))


@jobs_bp.route("/nearby", methods=["GET"])
@jwt_required()
def get_nearby_jobs():
    lat = request.args.get("lat", type=float)
    lng = request.args.get("lng", type=float)

    if lat is None or lng is None:
        return error_response("lat and lng query parameters are required")

    radius = request.args.get("radius_km", default=25, type=float)
    jobs = JobService.get_nearby_jobs(lat, lng, radius)
    return success_response(jobs)


@jobs_bp.route("/<int:job_id>", methods=["GET"])
@jwt_required()
def get_job(job_id):
    job = Job.query.get(job_id)
    if not job:
        return error_response("Job not found", 404)

    return success_response(job.to_dict(include_worker=True, include_customer=True))


@jobs_bp.route("/<int:job_id>/accept", methods=["POST"])
@jwt_required()
def accept_job(job_id):
    worker_id = int(get_jwt_identity())
    job, err = JobService.accept_job(job_id, worker_id)
    if err:
        return error_response(err)

    # Update payment with worker_id
    if job.payment:
        job.payment.worker_id = worker_id
        from src.extensions import db

        db.session.commit()

    # Notify customer
    worker = User.query.get(worker_id)
    NotificationService.notify_worker_accepted(job.customer_id, worker.full_name, job.id)

    return success_response(job.to_dict(include_worker=True))


@jobs_bp.route("/<int:job_id>/cancel", methods=["POST"])
@jwt_required()
def cancel_job(job_id):
    user_id = int(get_jwt_identity())
    job, err = JobService.cancel_job(job_id, user_id)
    if err:
        return error_response(err)

    # Refund payment
    PaymentService.refund_payment(job_id)

    return success_response(job.to_dict())


@jobs_bp.route("/<int:job_id>/mark-handoff-ready", methods=["POST"])
@jwt_required()
def mark_handoff_ready(job_id):
    worker_id = int(get_jwt_identity())
    job, err = JobService.mark_handoff_ready(job_id, worker_id)
    if err:
        return error_response(err)

    NotificationService.notify_handoff_ready(job.customer_id, job.id)
    return success_response(job.to_dict())


@jobs_bp.route("/<int:job_id>/confirm-complete", methods=["POST"])
@jwt_required()
def confirm_complete(job_id):
    customer_id = int(get_jwt_identity())
    job, err = JobService.confirm_complete(job_id, customer_id)
    if err:
        return error_response(err)

    # Capture payment
    payment, pay_err = PaymentService.capture_job_payment(job_id)

    # Notify parties
    NotificationService.notify_job_completed(job.customer_id, job.id)
    if job.worker_id:
        NotificationService.notify_payment_released(job.worker_id, job.id, job.worker_payout_cents)

    return success_response(job.to_dict(include_worker=True))


@jobs_bp.route("/history", methods=["GET"])
@jwt_required()
def job_history():
    user_id = int(get_jwt_identity())
    role = request.args.get("role", "customer")
    status = request.args.get("status")

    jobs = JobService.get_user_jobs(user_id, role, status)
    return success_response([j.to_dict() for j in jobs])
