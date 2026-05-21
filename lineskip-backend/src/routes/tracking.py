from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.services.tracking_service import TrackingService
from src.services.notification_service import NotificationService
from src.models.job import Job
from src.utils.responses import success_response, error_response

tracking_bp = Blueprint("tracking", __name__)


@tracking_bp.route("/<int:job_id>/checkin", methods=["POST"])
@jwt_required()
def checkin(job_id):
    worker_id = int(get_jwt_identity())
    data = request.get_json() or {}

    lat = data.get("lat")
    lng = data.get("lng")
    photo_url = data.get("photo_url")

    if lat is None or lng is None:
        return error_response("lat and lng are required")

    update, err = TrackingService.checkin(job_id, worker_id, lat, lng, photo_url)
    if err:
        return error_response(err)

    # Notify customer
    job = Job.query.get(job_id)
    if job:
        NotificationService.notify_worker_checked_in(job.customer_id, job_id)

    return success_response(update.to_dict())


@tracking_bp.route("/<int:job_id>/location", methods=["POST"])
@jwt_required()
def update_location(job_id):
    worker_id = int(get_jwt_identity())
    data = request.get_json() or {}

    lat = data.get("lat")
    lng = data.get("lng")

    if lat is None or lng is None:
        return error_response("lat and lng are required")

    update, err = TrackingService.update_location_for_job(job_id, worker_id, lat, lng)
    if err:
        return error_response(err)

    return success_response(update.to_dict())


@tracking_bp.route("/<int:job_id>/update", methods=["POST"])
@jwt_required()
def create_update(job_id):
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    update_type = data.get("update_type", "progress")
    note = data.get("note")
    photo_url = data.get("photo_url")
    lat = data.get("lat")
    lng = data.get("lng")

    update, err = TrackingService.create_job_update(
        job_id, user_id, update_type, note, photo_url, lat, lng
    )
    if err:
        return error_response(err)

    return success_response(update.to_dict())


@tracking_bp.route("/<int:job_id>/updates", methods=["GET"])
@jwt_required()
def get_updates(job_id):
    updates = TrackingService.get_job_updates(job_id)
    return success_response([u.to_dict() for u in updates])


@tracking_bp.route("/<int:job_id>/photo-update", methods=["POST"])
@jwt_required()
def photo_update(job_id):
    """Convenience endpoint for photo-only updates."""
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    photo_url = data.get("photo_url")
    if not photo_url:
        return error_response("photo_url is required")

    update, err = TrackingService.create_job_update(
        job_id,
        user_id,
        update_type="photo",
        note=data.get("note"),
        photo_url=photo_url,
        lat=data.get("lat"),
        lng=data.get("lng"),
    )
    if err:
        return error_response(err)

    return success_response(update.to_dict())
