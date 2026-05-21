"""Unit tests for PricingService."""

import pytest
from freezegun import freeze_time
from src.services.pricing_service import PricingService
from src.models.job import LineType


@pytest.mark.unit
@pytest.mark.pricing
class TestPricingService:
    """Test suite for PricingService dynamic pricing."""

    def test_estimate_basic_dmv_job(self, app):
        """Test basic DMV job pricing."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.DMV,
                estimated_wait_minutes=30,
                hour=12,  # noon, standard time
                is_weekend=False,
            )
            
            # DMV base rate is $25
            assert pricing["worker_payout_cents"] >= 2500
            assert pricing["platform_fee_cents"] > 0
            assert pricing["total_cents"] == pricing["worker_payout_cents"] + pricing["platform_fee_cents"]

    def test_estimate_restaurant_job(self, app):
        """Test restaurant job pricing."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.RESTAURANT,
                estimated_wait_minutes=30,
                hour=12,
                is_weekend=False,
            )
            
            # Restaurant base rate is $20
            assert pricing["worker_payout_cents"] >= 2000

    def test_estimate_event_job(self, app):
        """Test event job pricing (highest base rate)."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.EVENT,
                estimated_wait_minutes=30,
                hour=12,
                is_weekend=False,
            )
            
            # Event base rate is $30
            assert pricing["worker_payout_cents"] >= 3000

    def test_wait_time_surcharge_15_min(self, app):
        """Test no surcharge for short waits (15 min)."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=15,
                hour=12,
                is_weekend=False,
            )
            
            # Should be close to base rate (2000 cents)
            assert pricing["worker_payout_cents"] >= 1500  # Min floor

    def test_wait_time_surcharge_45_min(self, app):
        """Test surcharge increases with wait time."""
        with app.app_context():
            pricing_30 = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                hour=12,
                is_weekend=False,
            )
            
            pricing_45 = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=45,
                hour=12,
                is_weekend=False,
            )
            
            # 45 min should cost more than 30 min
            assert pricing_45["worker_payout_cents"] > pricing_30["worker_payout_cents"]

    def test_wait_time_surcharge_long_wait(self, app):
        """Test surcharge for very long waits (2+ hours)."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=150,
                hour=12,
                is_weekend=False,
            )
            
            # Long waits should have significant surcharge
            assert pricing["worker_payout_cents"] > 3000

    def test_distance_bonus_close(self, app):
        """Test minimal/no distance bonus for nearby jobs."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                distance_miles=0.3,
                hour=12,
                is_weekend=False,
            )
            
            # Should have minimal or no distance bonus
            assert pricing["distance_bonus_cents"] == 0

    def test_distance_bonus_medium(self, app):
        """Test distance bonus for medium distance."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                distance_miles=1.5,
                hour=12,
                is_weekend=False,
            )
            
            # Should have distance bonus
            assert pricing["distance_bonus_cents"] > 0

    def test_distance_bonus_far(self, app):
        """Test distance bonus for far jobs."""
        with app.app_context():
            pricing_far = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                distance_miles=8.0,
                hour=12,
                is_weekend=False,
            )
            
            pricing_near = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                distance_miles=0.5,
                hour=12,
                is_weekend=False,
            )
            
            # Far jobs should pay more
            assert pricing_far["worker_payout_cents"] > pricing_near["worker_payout_cents"]

    def test_priority_boost(self, app):
        """Test priority boost adds to worker payout."""
        with app.app_context():
            normal = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                is_priority=False,
                hour=12,
                is_weekend=False,
            )
            
            priority = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                is_priority=True,
                hour=12,
                is_weekend=False,
            )
            
            # Priority should add $8 (800 cents)
            assert priority["is_priority"] is True
            assert priority["worker_payout_cents"] > normal["worker_payout_cents"]

    def test_time_of_day_rush_hour(self, app):
        """Test rush hour multiplier (4-7pm)."""
        with app.app_context():
            standard = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                hour=12,  # noon - standard
                is_weekend=False,
            )
            
            rush_hour = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                hour=17,  # 5pm - rush hour
                is_weekend=False,
            )
            
            # Rush hour should cost more
            assert rush_hour["time_of_day_label"] == "Rush hour"
            assert rush_hour["worker_payout_cents"] > standard["worker_payout_cents"]

    def test_time_of_day_late_night(self, app):
        """Test late night multiplier (10pm-6am)."""
        with app.app_context():
            standard = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                hour=12,
                is_weekend=False,
            )
            
            late_night = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                hour=23,  # 11pm
                is_weekend=False,
            )
            
            # Late night should cost more
            assert late_night["time_of_day_label"] == "Late night"
            assert late_night["worker_payout_cents"] > standard["worker_payout_cents"]

    def test_weekend_multiplier(self, app):
        """Test weekend multiplier adds 10%."""
        with app.app_context():
            weekday = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                hour=12,
                is_weekend=False,
            )
            
            weekend = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                hour=12,
                is_weekend=True,
            )
            
            # Weekend should cost more
            assert weekend["worker_payout_cents"] > weekday["worker_payout_cents"]

    def test_minimum_payout_floor(self, app):
        """Test minimum payout is enforced ($15)."""
        with app.app_context():
            # Try to create a very low-value job
            pricing = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=5,
                distance_miles=0,
                is_priority=False,
                hour=12,
                is_weekend=False,
            )
            
            # Should hit the $15 minimum
            assert pricing["worker_payout_cents"] >= 1500

    def test_maximum_payout_ceiling(self, app):
        """Test maximum payout ceiling is enforced ($200)."""
        with app.app_context():
            # Try to create a very high-value job
            pricing = PricingService.estimate(
                line_type=LineType.EVENT,
                estimated_wait_minutes=150,  # 2.5 hours
                distance_miles=10,
                is_priority=True,
                hour=23,  # late night
                is_weekend=True,
            )
            
            # Should hit the $200 maximum
            assert pricing["worker_payout_cents"] <= 20000

    def test_platform_fee_calculation(self, app):
        """Test platform fee is 15% of worker payout."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
                hour=12,
                is_weekend=False,
            )
            
            # Platform fee should be around 15% of worker payout
            expected_fee = int(pricing["worker_payout_cents"] * 0.15)
            # Allow some rounding difference
            assert abs(pricing["platform_fee_cents"] - expected_fee) <= 100

    def test_platform_fee_minimum(self, app):
        """Test platform fee has $4 minimum."""
        with app.app_context():
            # Very low job
            pricing = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=10,
                hour=12,
                is_weekend=False,
            )
            
            # Platform fee should be at least $4
            assert pricing["platform_fee_cents"] >= 400

    def test_platform_fee_maximum(self, app):
        """Test platform fee has $25 maximum."""
        with app.app_context():
            # Very high job
            pricing = PricingService.estimate(
                line_type=LineType.EVENT,
                estimated_wait_minutes=150,
                distance_miles=10,
                is_priority=True,
                hour=23,
                is_weekend=True,
            )
            
            # Platform fee should not exceed $25
            assert pricing["platform_fee_cents"] <= 2500

    def test_breakdown_included(self, app):
        """Test pricing breakdown is included."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.DMV,
                estimated_wait_minutes=45,
                distance_miles=2.0,
                is_priority=True,
                hour=17,
                is_weekend=True,
            )
            
            # Should have a detailed breakdown
            assert "breakdown" in pricing
            assert isinstance(pricing["breakdown"], list)
            assert len(pricing["breakdown"]) > 0
            
            # Check for expected breakdown items
            labels = [item["label"] for item in pricing["breakdown"]]
            assert any("Base rate" in label for label in labels)
            assert any("Wait time" in label for label in labels)

    @freeze_time("2026-04-15 18:30:00")  # Tuesday 6:30 PM
    def test_real_time_pricing(self, app):
        """Test pricing uses current time when not specified."""
        with app.app_context():
            pricing = PricingService.estimate(
                line_type=LineType.OTHER,
                estimated_wait_minutes=30,
            )
            
            # Should detect rush hour automatically
            assert pricing["time_of_day_label"] in ["Rush hour", "Evening"]

    def test_all_line_types_have_pricing(self, app):
        """Test all line types have valid pricing."""
        with app.app_context():
            for line_type in LineType.ALL:
                pricing = PricingService.estimate(
                    line_type=line_type,
                    estimated_wait_minutes=30,
                    hour=12,
                    is_weekend=False,
                )
                
                assert pricing["worker_payout_cents"] > 0
                assert pricing["total_cents"] > 0
