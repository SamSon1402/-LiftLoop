import random

import pytest

from liftloop.lift import StorePeriodSales, estimate_lift


def _panel(n: int, group: str, pre: float, flight: float, noise: float, seed: int):
    rng = random.Random(seed)
    return [
        StorePeriodSales(
            store_id=f"{group}-{i}",
            group=group,
            pre_sales=pre + rng.gauss(0, noise),
            flight_sales=flight + rng.gauss(0, noise),
        )
        for i in range(n)
    ]


def test_no_effect_is_not_significant():
    # both groups follow the same +10% trend -> no incremental lift
    sales = _panel(60, "exposed", 100, 110, 4, 1) + _panel(60, "control", 100, 110, 4, 2)
    r = estimate_lift(sales, flight_days=14, n_bootstrap=1000)
    assert abs(r.relative_lift) < 0.03
    assert not r.is_significant
    assert r.ci_low < 0 < r.ci_high


def test_positive_effect_is_significant():
    # control flat, exposed +13% -> clear incremental lift
    sales = _panel(80, "exposed", 100, 113, 3, 1) + _panel(80, "control", 100, 100, 3, 2)
    r = estimate_lift(sales, flight_days=14, n_bootstrap=1000)
    assert r.relative_lift > 0.08
    assert r.is_significant
    assert r.incremental_total > 0


def test_requires_both_groups():
    with pytest.raises(ValueError):
        estimate_lift(_panel(10, "exposed", 100, 110, 1, 1), flight_days=14)
