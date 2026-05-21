from datetime import datetime, timezone
from src.extensions import db


class Rating(db.Model):
    __tablename__ = "ratings"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False, index=True)
    rater_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    rated_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    stars = db.Column(db.Integer, nullable=False)  # 1-5
    review = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    rater = db.relationship("User", foreign_keys=[rater_id], backref="ratings_given")
    rated_user = db.relationship("User", foreign_keys=[rated_user_id], backref="ratings_received")

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "rater_id": self.rater_id,
            "rated_user_id": self.rated_user_id,
            "stars": self.stars,
            "review": self.review,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
