"""
Notification service stub for MVP.

Uses Expo push notifications. Replace with actual Expo push API calls.
For MVP, this logs notifications. In production, integrate with:
- Expo Push Notification service
- or Firebase Cloud Messaging (FCM)
- or Apple Push Notification service (APNs)
"""

import logging

logger = logging.getLogger(__name__)


class NotificationService:
    @staticmethod
    def send_push(user_id: int, title: str, body: str, data: dict = None):
        """Send a push notification to a user."""
        # In production: look up user's Expo push token and send via Expo API
        logger.info(f"PUSH NOTIFICATION → user={user_id} title='{title}' body='{body}' data={data}")
        return True

    # --- Customer notifications ---

    @staticmethod
    def notify_request_live(customer_id: int, job_id: int):
        return NotificationService.send_push(
            customer_id,
            "Request is live!",
            "Your line holder request is now visible to nearby workers.",
            {"type": "job_created", "job_id": job_id},
        )

    @staticmethod
    def notify_worker_accepted(customer_id: int, worker_name: str, job_id: int):
        return NotificationService.send_push(
            customer_id,
            "Worker accepted!",
            f"{worker_name} accepted your request.",
            {"type": "job_accepted", "job_id": job_id},
        )

    @staticmethod
    def notify_worker_checked_in(customer_id: int, job_id: int):
        return NotificationService.send_push(
            customer_id,
            "Worker checked in",
            "Your worker has arrived and checked in.",
            {"type": "job_checked_in", "job_id": job_id},
        )

    @staticmethod
    def notify_handoff_ready(customer_id: int, job_id: int):
        return NotificationService.send_push(
            customer_id,
            "Handoff ready!",
            "Your worker is ready for handoff. Head over now!",
            {"type": "handoff_ready", "job_id": job_id},
        )

    @staticmethod
    def notify_job_completed(customer_id: int, job_id: int):
        return NotificationService.send_push(
            customer_id,
            "Job complete",
            "Your line holding job is complete. Rate your worker!",
            {"type": "job_completed", "job_id": job_id},
        )

    # --- Worker notifications ---

    @staticmethod
    def notify_new_nearby_job(worker_id: int, job_id: int, place_name: str, amount_cents: int):
        amount_str = f"${amount_cents / 100:.2f}"
        return NotificationService.send_push(
            worker_id,
            "New job nearby!",
            f"{place_name} — {amount_str}",
            {"type": "new_job", "job_id": job_id},
        )

    @staticmethod
    def notify_payment_released(worker_id: int, job_id: int, amount_cents: int):
        amount_str = f"${amount_cents / 100:.2f}"
        return NotificationService.send_push(
            worker_id,
            "Payment released!",
            f"You earned {amount_str}.",
            {"type": "payment_released", "job_id": job_id},
        )

    @staticmethod
    def notify_customer_on_way(worker_id: int, job_id: int):
        return NotificationService.send_push(
            worker_id,
            "Customer on the way",
            "The customer is heading to the location.",
            {"type": "customer_on_way", "job_id": job_id},
        )
