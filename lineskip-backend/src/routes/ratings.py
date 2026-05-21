from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.extensions import db
from src.models.rating import Rating
from src.models.job import Job, JobStatus
from src.models.user import User
from src.utils.responses import success_response, error_response
from src.utils.validators import validate_rating

ratings_bp = Blueprint("ratings", __name__)


@ratings_bp.route("/<int:job_id>/rate", methods=["POST"])
@jwt_required()
def rate_job(job_id):
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    stars = data.get("stars")
    review = data.get("review")

    if not stars or not validate_rating(stars):
        return error_response("stars must be between 1 and 5")

    job = Job.query.get(job_id)
    if not job:
        return error_response("Job not found", 404)

    if job.status != JobStatus.COMPLETED:
        return error_response("Can only rate completed jobs")

    if job.customer_id != user_id and job.worker_id != user_id:
        return error_response("Not authorized to rate this job")

    # Determine who is being rated
    if user_id == job.customer_id:
        rated_user_id = job.worker_id
    else:
        rated_user_id = job.customer_id

    if not rated_user_id:
        return error_response("No user to rate")

    # Check for duplicate rating
    existing = Rating.query.filter_by(job_id=job_id, rater_id=user_id).first()
    if existing:
        return error_response("You already rated this job")

    rating = Rating(
        job_id=job_id,
        rater_id=user_id,
        rated_user_id=rated_user_id,
        stars=stars,
        review=review,
    )
    db.session.add(rating)

    # Update user's average rating
    rated_user = User.query.get(rated_user_id)
    if rated_user:
        total_stars = rated_user.rating_avg * rated_user.rating_count + stars
        rated_user.rating_count += 1
        rated_user.rating_avg = round(total_stars / rated_user.rating_count, 2)

    db.session.commit()

    return success_response(rating.to_dict())
