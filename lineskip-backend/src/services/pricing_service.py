"""
Dynamic pricing engine for LineSkip.

Price is determined by five factors:
  1. Line type — base rate varies by venue category
  2. Estimated wait time — longer waits cost more (smooth linear curve)
  3. Time of day — rush hours and late-night carry surcharges
  4. Distance — travel incentive so workers accept jobs further away
  5. Priority — optional customer boost for faster acceptance

The customer never sets the price.  They provide the job details and
the system returns a transparent breakdown:
  • worker_payout_cents  — what the worker earns
  • platform_fee_cents   — LineSkip's service fee
  • total_cents          — what the customer is charged
"""

from datetime import datetime, timezone
from flask import current_app
from math import ceil


# ------------------------------------------------------------------ helpers ---


def _get_hour_now() -> int:
    """Current hour in UTC (0-23).  Override in tests."""
    return datetime.now(timezone.utc).hour


def _is_weekend_now() -> bool:
    """Is today Saturday or Sunday (UTC)?"""
    return datetime.now(timezone.utc).weekday() >= 5


# -------------------------------------------------------------- core logic ---


class PricingService:
    """Calculate job pricing from config rules."""

    # ---------- public API ----------

    @staticmethod
    def estimate(
        line_type: str,
        estimated_wait_minutes: int,
        distance_miles: float = 0.0,
        is_priority: bool = False,
        hour: int | None = None,
        is_weekend: bool | None = None,
    ) -> dict:
        """
        Return a pricing breakdown **before** a job is created.

        Parameters
        ----------
        line_type : str              – one of dmv, restaurant, event, retail, other
        estimated_wait_minutes : int – expected wait in minutes
        distance_miles : float       – approx worker travel distance (0 if unknown)
        is_priority : bool           – customer opted for speed priority
        hour : int | None            – override current hour (for testing / scheduling)
        is_weekend : bool | None     – override weekend flag

        Returns
        -------
        dict with worker_payout_cents, platform_fee_cents, total_cents,
             and a human-readable ``breakdown`` list.
        """
        cfg = current_app.config

        if hour is None:
            hour = _get_hour_now()
        if is_weekend is None:
            is_weekend = _is_weekend_now()

        # --- 1. Base rate by line type ---
        base_rates: dict = cfg["PRICING_BASE_RATES"]
        base_cents: int = base_rates.get(line_type, base_rates["other"])

        # --- 2. Wait-time surcharge (smooth linear curve) ---
        wait_tiers: list[dict] = cfg["PRICING_WAIT_SURCHARGE"]
        wait_surcharge = 0
        for tier in wait_tiers:
            if estimated_wait_minutes <= tier["up_to_minutes"]:
                wait_surcharge = tier["surcharge_cents"]
                break
        else:
            wait_surcharge = wait_tiers[-1]["surcharge_cents"]

        # --- 3. Distance / travel incentive ---
        distance_tiers: list[dict] = cfg.get("PRICING_DISTANCE_TIERS", [])
        distance_bonus = 0
        for tier in distance_tiers:
            if distance_miles <= tier["up_to_miles"]:
                distance_bonus = tier["bonus_cents"]
                break
        else:
            if distance_tiers:
                distance_bonus = distance_tiers[-1]["bonus_cents"]

        # --- 4. Time-of-day multiplier ---
        tod_tiers: list[dict] = cfg["PRICING_TIME_OF_DAY"]
        tod_multiplier = 1.0
        tod_label = "Standard"
        for tod in tod_tiers:
            if tod["start_hour"] <= hour < tod["end_hour"]:
                tod_multiplier = tod["multiplier"]
                tod_label = tod["label"]
                break

        # --- 5. Weekend boost ---
        weekend_mult: float = cfg.get("PRICING_WEEKEND_MULTIPLIER", 1.0)
        if is_weekend:
            tod_multiplier *= weekend_mult

        # --- 5b. Cap the total multiplier ---
        max_mult: float = cfg.get("PRICING_MAX_MULTIPLIER", 1.70)
        tod_multiplier = min(tod_multiplier, max_mult)

        # --- 6. Priority boost ---
        priority_boost: int = cfg.get("PRICING_PRIORITY_BOOST_CENTS", 0)
        priority_cents = priority_boost if is_priority else 0

        # --- 7. Compute worker payout ---
        subtotal = base_cents + wait_surcharge + distance_bonus
        raw = subtotal * tod_multiplier + priority_cents
        worker_payout_cents = int(ceil(raw / 100) * 100)  # Round up to nearest $1

        # Floor & ceiling
        min_payout: int = cfg.get("PRICING_MIN_PAYOUT_CENTS", 1500)
        max_payout: int = cfg.get("PRICING_MAX_PAYOUT_CENTS", 20000)
        worker_payout_cents = max(min_payout, min(max_payout, worker_payout_cents))

        # --- 8. Platform fee ---
        fee_rate: float = cfg.get("PRICING_PLATFORM_FEE_RATE", 0.15)
        fee_min: int = cfg.get("PRICING_PLATFORM_FEE_MIN_CENTS", 400)
        fee_max: int = cfg.get("PRICING_PLATFORM_FEE_MAX_CENTS", 2500)
        platform_fee_cents = int(ceil(worker_payout_cents * fee_rate))
        platform_fee_cents = max(fee_min, min(fee_max, platform_fee_cents))

        total_cents = worker_payout_cents + platform_fee_cents

        # Human-readable breakdown for the client
        breakdown = [
            {"label": f"Base rate ({line_type.replace('_', ' ').title()})", "cents": base_cents},
            {"label": f"Wait time (~{estimated_wait_minutes} min)", "cents": wait_surcharge},
        ]
        if distance_bonus > 0:
            breakdown.append({"label": "Travel distance", "cents": distance_bonus})
        if priority_cents > 0:
            breakdown.append({"label": "Speed priority", "cents": priority_cents})
        if tod_multiplier != 1.0:
            adjustment_cents = worker_payout_cents - (subtotal + priority_cents)
            breakdown.append({"label": f"{tod_label} pricing", "cents": adjustment_cents})

        return {
            "worker_payout_cents": worker_payout_cents,
            "platform_fee_cents": platform_fee_cents,
            "total_cents": total_cents,
            "breakdown": breakdown,
            "time_of_day_label": tod_label,
            "time_of_day_multiplier": round(tod_multiplier, 2),
            "is_priority": is_priority,
            "distance_bonus_cents": distance_bonus,
        }
