from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from src.extensions import db
from src.models.job import Job, JobStatus
from src.models.user import User
from src.models.payment import Payment
from src.utils.responses import success_response, error_response

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/jobs", methods=["GET"])
@jwt_required()
def list_jobs():
    """Admin: list all jobs with optional status filter."""
    status = request.args.get("status")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)

    query = Job.query
    if status:
        query = query.filter_by(status=status)

    pagination = query.order_by(Job.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return success_response(
        {
            "jobs": [
                j.to_dict(include_worker=True, include_customer=True) for j in pagination.items
            ],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
        }
    )


@admin_bp.route("/jobs/<int:job_id>/dispute", methods=["POST"])
@jwt_required()
def flag_dispute(job_id):
    """Admin: flag a job as disputed."""
    job = Job.query.get(job_id)
    if not job:
        return error_response("Job not found", 404)

    job.status = JobStatus.DISPUTED
    from src.extensions import db

    db.session.commit()
    return success_response(job.to_dict())


@admin_bp.route("/stats", methods=["GET"])
@jwt_required()
def stats():
    """Admin: basic platform stats."""
    total_users = User.query.count()
    total_jobs = Job.query.count()
    completed_jobs = Job.query.filter_by(status=JobStatus.COMPLETED).count()
    active_jobs = Job.query.filter(Job.status.in_(JobStatus.ACTIVE)).count()
    total_revenue = (
        Payment.query.with_entities(db.func.sum(Payment.platform_fee_cents)).scalar() or 0
    )

    return success_response(
        {
            "total_users": total_users,
            "total_jobs": total_jobs,
            "completed_jobs": completed_jobs,
            "active_jobs": active_jobs,
            "total_revenue_cents": total_revenue,
        }
    )
