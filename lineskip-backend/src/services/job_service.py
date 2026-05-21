from datetime import datetime, timezone
from src.extensions import db
from src.models.job import Job, JobStatus
from src.models.worker_profile import WorkerProfile
from src.utils.geo import haversine_distance
from src.services.pricing_service import PricingService


class JobService:
    @staticmethod
    def create_job(customer_id: int, data: dict):
        line_type = data.get("line_type", "other")
        wait_minutes = data.get("estimated_wait_minutes", 30)
        is_priority = data.get("is_priority", False)

        # Price is system-determined, not customer-set
        pricing = PricingService.estimate(
            line_type,
            wait_minutes,
            is_priority=is_priority,
        )

        job = Job(
            customer_id=customer_id,
            title=data.get("title"),
            line_type=line_type,
            place_name=data["place_name"],
            address=data["address"],
            lat=data["lat"],
            lng=data["lng"],
            notes=data.get("notes"),
            estimated_wait_minutes=wait_minutes,
            customer_arrival_eta_minutes=data.get("customer_arrival_eta_minutes"),
            worker_payout_cents=pricing["worker_payout_cents"],
            platform_fee_cents=pricing["platform_fee_cents"],
            total_amount_cents=pricing["total_cents"],
            time_of_day_label=pricing.get("time_of_day_label"),
            is_priority=is_priority,
            distance_bonus_cents=pricing.get("distance_bonus_cents", 0),
            status=JobStatus.OPEN,
        )
        db.session.add(job)
        db.session.commit()
        return job, None

    @staticmethod
    def get_nearby_jobs(lat: float, lng: float, radius_km: float = 25):
        open_jobs = Job.query.filter_by(status=JobStatus.OPEN).all()

        nearby = []
        for job in open_jobs:
            distance = haversine_distance(lat, lng, job.lat, job.lng)
            if distance <= radius_km:
                job_data = job.to_feed_dict()
                job_data["distance_km"] = round(distance, 2)
                job_data["distance_miles"] = round(distance * 0.621371, 2)
                nearby.append(job_data)

        nearby.sort(key=lambda x: x["distance_km"])
        return nearby

    @staticmethod
    def accept_job(job_id: int, worker_id: int):
        job = Job.query.get(job_id)
        if not job:
            return None, "Job not found"

        if job.status != JobStatus.OPEN:
            return None, "Job is no longer available"

        profile = WorkerProfile.query.filter_by(user_id=worker_id).first()
        if not profile:
            return None, "Worker profile not found"

        job.worker_id = worker_id
        job.status = JobStatus.ACCEPTED
        job.accepted_at = datetime.now(timezone.utc)
        db.session.commit()

        return job, None

    @staticmethod
    def cancel_job(job_id: int, user_id: int):
        job = Job.query.get(job_id)
        if not job:
            return None, "Job not found"

        if job.status in (JobStatus.COMPLETED, JobStatus.CANCELLED):
            return None, "Job cannot be cancelled"

        if job.customer_id != user_id and job.worker_id != user_id:
            return None, "Not authorized to cancel this job"

        job.status = JobStatus.CANCELLED
        job.cancelled_at = datetime.now(timezone.utc)
        db.session.commit()

        return job, None

    @staticmethod
    def mark_handoff_ready(job_id: int, worker_id: int):
        job = Job.query.get(job_id)
        if not job:
            return None, "Job not found"

        if job.worker_id != worker_id:
            return None, "Not authorized"

        if job.status not in (JobStatus.CHECKED_IN, JobStatus.IN_LINE):
            return None, "Job must be checked in or in line first"

        job.status = JobStatus.HANDOFF_READY
        db.session.commit()
        return job, None

    @staticmethod
    def confirm_complete(job_id: int, customer_id: int):
        job = Job.query.get(job_id)
        if not job:
            return None, "Job not found"

        if job.customer_id != customer_id:
            return None, "Not authorized"

        if job.status != JobStatus.HANDOFF_READY:
            return None, "Job must be in handoff-ready status"

        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now(timezone.utc)
        db.session.commit()

        return job, None

    @staticmethod
    def get_user_jobs(user_id: int, role: str, status_filter: str = None):
        if role == "customer":
            query = Job.query.filter_by(customer_id=user_id)
        else:
            query = Job.query.filter_by(worker_id=user_id)

        if status_filter:
            query = query.filter_by(status=status_filter)

        return query.order_by(Job.created_at.desc()).all()
