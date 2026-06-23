"""Incrementality estimation for in-store Retail Media campaigns.

Design: matched-market difference-in-differences. Exposed stores ran the
campaign; matched control stores did not. We compare the change in sales from a
pre-period baseline to the campaign flight across the two groups, so anything
that moved both groups (seasonality, weather, national promotions) cancels out
and what remains is the campaign's incremental effect.

    counterfactual = exposed_pre * (control_flight / control_pre)
    relative_lift  = exposed_flight / counterfactual - 1

The point estimate is cheap to compute in BigQuery (see dbt `campaign_lift`); the
confidence interval and p-value come from a store-level bootstrap so we don't
lean on a normality assumption the sales data rarely satisfies.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class StorePeriodSales:
    store_id: str
    group: str            # 'exposed' | 'control'
    pre_sales: float      # mean daily sales, pre-period
    flight_sales: float   # mean daily sales, campaign flight


@dataclass
class LiftResult:
    relative_lift: float          # 0.084 == +8.4%
    incremental_per_store: float  # € over the whole flight
    incremental_total: float      # € across all exposed stores
    ci_low: float
    ci_high: float
    p_value: float
    n_exposed: int
    n_control: int

    @property
    def is_significant(self) -> bool:
        return self.p_value < 0.05


def _relative_lift(exposed: list[StorePeriodSales], control: list[StorePeriodSales]) -> float:
    """Difference-in-differences relative lift for one (re)sample of stores."""
    ctrl_pre = mean(s.pre_sales for s in control)
    ctrl_flight = mean(s.flight_sales for s in control)
    exp_pre = mean(s.pre_sales for s in exposed)
    exp_flight = mean(s.flight_sales for s in exposed)

    counterfactual = exp_pre * (ctrl_flight / ctrl_pre)
    return exp_flight / counterfactual - 1


def estimate_lift(
    sales: list[StorePeriodSales],
    *,
    flight_days: int,
    n_bootstrap: int = 2000,
    seed: int = 7,
) -> LiftResult:
    """Estimate relative lift, incremental € and a bootstrap 95% CI / p-value."""
    exposed = [s for s in sales if s.group == "exposed"]
    control = [s for s in sales if s.group == "control"]
    if not exposed or not control:
        raise ValueError("need both exposed and control stores")

    point = _relative_lift(exposed, control)

    # Incremental € straight from the group means, then scaled over the flight.
    exp_pre = mean(s.pre_sales for s in exposed)
    exp_flight = mean(s.flight_sales for s in exposed)
    ctrl_pre = mean(s.pre_sales for s in control)
    ctrl_flight = mean(s.flight_sales for s in control)
    counterfactual_daily = exp_pre * (ctrl_flight / ctrl_pre)
    incremental_per_store = (exp_flight - counterfactual_daily) * flight_days
    incremental_total = incremental_per_store * len(exposed)

    # Store-level bootstrap: resample stores with replacement, recompute the lift.
    rng = random.Random(seed)
    samples = sorted(
        _relative_lift(
            [rng.choice(exposed) for _ in exposed],
            [rng.choice(control) for _ in control],
        )
        for _ in range(n_bootstrap)
    )
    ci_low = samples[int(0.025 * n_bootstrap)]
    ci_high = samples[int(0.975 * n_bootstrap)]

    # Two-sided bootstrap p-value: mass on the far side of zero, doubled.
    share_below = sum(1 for s in samples if s <= 0) / n_bootstrap
    p_value = 2 * min(share_below, 1 - share_below)

    return LiftResult(
        relative_lift=point,
        incremental_per_store=incremental_per_store,
        incremental_total=incremental_total,
        ci_low=ci_low,
        ci_high=ci_high,
        p_value=p_value,
        n_exposed=len(exposed),
        n_control=len(control),
    )
