"""Select control stores that resemble the exposed stores.

Controls must look like the exposed group *before* the campaign, or the
difference-in-differences comparison is not fair. We match on banner and country
(hard constraints) and nearest pre-period sales (soft), and never reuse a store
as a control for more than one exposed store.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StoreFeatures:
    store_id: str
    country: str
    banner: str
    pre_sales: float


def select_controls(
    exposed: list[StoreFeatures],
    pool: list[StoreFeatures],
    *,
    per_exposed: int = 1,
) -> dict[str, list[str]]:
    """Greedy nearest-neighbour matching on pre-period sales within banner+country.

    Returns {exposed_store_id: [control_store_id, ...]}. Each control is used once.
    """
    used: set[str] = set()
    matches: dict[str, list[str]] = {}
    for ex in exposed:
        candidates = sorted(
            (
                c for c in pool
                if c.store_id not in used
                and c.country == ex.country
                and c.banner == ex.banner
            ),
            key=lambda c: abs(c.pre_sales - ex.pre_sales),
        )
        chosen = candidates[:per_exposed]
        matches[ex.store_id] = [c.store_id for c in chosen]
        used.update(c.store_id for c in chosen)
    return matches
