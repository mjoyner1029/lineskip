from datetime import datetime, timezone
from flask import current_app
from src.extensions import db
from src.models.job import Job, JobStatus
from src.models.job_update import JobUpdate, UpdateType
from src.models.worker_profile import WorkerProfile
from src.utils.geo import is_within_radius


class TrackingService:
    @staticmethod
    def checkin(job_id: int, worker_id: int, lat: float, lng: float, photo_url: str = None):
        job = Job.query.get(job_id)
        if not job:
            return None, "Job not found"

        if job.worker_id != worker_id:
            return None, "Not authorized"

        if job.status != JobStatus.ACCEPTED and job.status != JobStatus.EN_ROUTE:
            return None, "Job must be accepted or en-route to check in"

        # Verify GPS proximity
        max_radius = current_app.config["MAX_CHECKIN_RADIUS_METERS"]
        if not is_within_radius(lat, lng, job.lat, job.lng, max_radius):
            return None, f"You must be within {max_radius}m of the job location to check in"

        # Create check-in update
        update = JobUpdate(
            job_id=job_id,
            user_id=worker_id,
            update_type=UpdateType.CHECKIN,
            note="Worker checked in",
            photo_url=photo_url,
            lat=lat,
            lng=lng,
        )
        db.session.add(update)

        job.status = JobStatus.CHECKED_IN
        job.checked_in_at = datetime.now(timezone.utc)
        db.session.commit()

        return update, None

    @staticmethod
    def update_worker_location(worker_id: int, lat: float, lng: float):
        profile = WorkerProfile.query.filter_by(user_id=worker_id).first()
        if not profile:
            return None, "Worker profile not found"

        profile.current_lat = lat
        profile.current_lng = lng
        profile.last_location_at = datetime.now(timezone.utc)
        db.session.commit()

        return {"lat": lat, "lng": lng}, None

    @staticmethod
    def create_job_update(
        job_id: int,
        user_id: int,
        update_type: str,
        note: str = None,
        photo_url: str = None,
        lat: float = None,
        lng: float = None,
    ):
        job = Job.query.get(job_id)
        if not job:
            return None, "Job not found"

        if job.worker_id != user_id and job.customer_id != user_id:
            return None, "Not authorized"

        update = JobUpdate(
            job_id=job_id,
            user_id=user_id,
            update_type=update_type,
            note=note,
            photo_url=photo_url,
            lat=lat,
            lng=lng,
        )
        db.session.add(update)

        # If worker sends progress update, set in_line status
        if update_type == UpdateType.PROGRESS and job.status == JobStatus.CHECKED_IN:
            job.status = JobStatus.IN_LINE

        db.session.commit()
        return update, None

    @staticmethod
    def get_job_updates(job_id: int):
        return JobUpdate.query.filter_by(job_id=job_id).order_by(JobUpdate.created_at.desc()).all()

    @staticmethod
    def update_location_for_job(job_id: int, worker_id: int, lat: float, lng: float):
        job = Job.query.get(job_id)
        if not job:
            return None, "Job not found"
        if job.worker_id != worker_id:
            return None, "Not authorized"

        update = JobUpdate(
            job_id=job_id,
            user_id=worker_id,
            update_type=UpdateType.LOCATION,
            lat=lat,
            lng=lng,
        )
        db.session.add(update)

        # Also update worker profile location
        profile = WorkerProfile.query.filter_by(user_id=worker_id).first()
        if profile:
            profile.current_lat = lat
            profile.current_lng = lng
            profile.last_location_at = datetime.now(timezone.utc)

        db.session.commit()
        return update, None
