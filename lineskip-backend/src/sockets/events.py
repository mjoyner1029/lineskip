from flask_socketio import emit, join_room, leave_room
from flask_jwt_extended import decode_token
from src.extensions import socketio
import logging

logger = logging.getLogger(__name__)


@socketio.on("connect")
def handle_connect(auth=None):
    """Client connects with JWT token for authentication."""
    logger.info("Client connected")
    if auth and "token" in auth:
        try:
            decoded = decode_token(auth["token"])
            user_id = decoded["sub"]
            # Join user's personal room for targeted notifications
            join_room(f"user_{user_id}")
            emit("connected", {"user_id": user_id})
        except Exception as e:
            logger.error(f"Socket auth failed: {e}")
            emit("error", {"message": "Authentication failed"})
    else:
        emit("connected", {"message": "Connected (unauthenticated)"})


@socketio.on("disconnect")
def handle_disconnect():
    logger.info("Client disconnected")


@socketio.on("join_job")
def handle_join_job(data):
    """Join a job room to receive real-time updates for that job."""
    job_id = data.get("job_id")
    if job_id:
        join_room(f"job_{job_id}")
        emit("joined_job", {"job_id": job_id})


@socketio.on("leave_job")
def handle_leave_job(data):
    """Leave a job room."""
    job_id = data.get("job_id")
    if job_id:
        leave_room(f"job_{job_id}")


@socketio.on("worker_location")
def handle_worker_location(data):
    """Worker sends location update, broadcast to job room."""
    job_id = data.get("job_id")
    lat = data.get("lat")
    lng = data.get("lng")

    if job_id and lat and lng:
        emit(
            "worker_location_updated",
            {"job_id": job_id, "lat": lat, "lng": lng},
            room=f"job_{job_id}",
            include_self=False,
        )


# --- Utility functions for emitting events from services ---


def emit_job_created(job_data: dict, worker_ids: list = None):
    """Notify nearby workers of a new job."""
    if worker_ids:
        for wid in worker_ids:
            socketio.emit("job_created", job_data, room=f"user_{wid}")
    else:
        socketio.emit("job_created", job_data)


def emit_job_accepted(job_id: int, customer_id: int, worker_data: dict):
    """Notify customer that a worker accepted."""
    socketio.emit(
        "job_accepted",
        {"job_id": job_id, "worker": worker_data},
        room=f"user_{customer_id}",
    )
    socketio.emit(
        "job_accepted",
        {"job_id": job_id, "worker": worker_data},
        room=f"job_{job_id}",
    )


def emit_job_update(job_id: int, update_data: dict):
    """Broadcast a job update to everyone in the job room."""
    socketio.emit("job_update_created", update_data, room=f"job_{job_id}")


def emit_job_status_change(job_id: int, status: str, data: dict = None):
    """Broadcast job status change."""
    payload = {"job_id": job_id, "status": status}
    if data:
        payload.update(data)
    socketio.emit("job_status_changed", payload, room=f"job_{job_id}")


def emit_handoff_ready(job_id: int, customer_id: int):
    socketio.emit("handoff_ready", {"job_id": job_id}, room=f"user_{customer_id}")
    socketio.emit("handoff_ready", {"job_id": job_id}, room=f"job_{job_id}")


def emit_job_completed(job_id: int):
    socketio.emit("job_completed", {"job_id": job_id}, room=f"job_{job_id}")
