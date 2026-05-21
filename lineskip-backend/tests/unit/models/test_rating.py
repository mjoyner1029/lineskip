"""Unit tests for Rating model."""

import pytest
from src.models.rating import Rating
from tests.factories import RatingFactory, CompletedJobFactory


@pytest.mark.unit
class TestRatingModel:
    """Test suite for Rating model."""

    def test_create_rating(self, db, completed_job):
        """Test creating a rating."""
        rating = Rating(
            job_id=completed_job.id,
            rater_id=completed_job.customer_id,
            rated_user_id=completed_job.worker_id,
            stars=5,
            review="Excellent service!",
        )
        db.session.add(rating)
        db.session.commit()
        
        assert rating.id is not None
        assert rating.stars == 5
        assert rating.review == "Excellent service!"

    def test_rating_factory(self, db):
        """Test creating rating with factory."""
        rating = RatingFactory()
        
        assert rating.id is not None
        assert 1 <= rating.stars <= 5

    def test_rating_range(self, db):
        """Test different rating values."""
        for stars_value in range(1, 6):
            rating = RatingFactory(stars=stars_value)
            assert rating.stars == stars_value

    def test_rating_with_comment(self, db):
        """Test rating with detailed review."""
        review_text = "Very professional, on time, kept me updated throughout."
        rating = RatingFactory(stars=5, review=review_text)
        
        assert rating.review == review_text

    def test_rating_without_comment(self, db):
        """Test rating without review."""
        rating = RatingFactory(review=None)
        
        assert rating.review is None
        assert rating.stars is not None
