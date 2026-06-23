"""LiftLoop measurement entrypoint.

dbt build (exposures, sales, campaign_lift) → load the per-store panel → estimate
incremental lift with a CI / p-value → write the result back to BigQuery.

Small and mid-size campaigns run the local difference-in-differences estimator.
Campaigns above `vertex_store_threshold` exposed stores are handed to a Vertex AI
custom job that fits a learned counterfactual and writes its own result row.
"""
from __future__ import annotations

import argparse
import logging
import subprocess

from google.cloud import bigquery

from liftloop import attribution, vertex
from liftloop.config import settings
from liftloop.lift import estimate_lift

log = logging.getLogger("liftloop")


def measure(campaign_id: str, flight_days: int, *, build: bool = True) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    client = bigquery.Client(project=settings.project_id, location=settings.location)

    if build:
        log.info("dbt: building exposure + sales + campaign_lift models")
        subprocess.run(["dbt", "build", "--target", "prod"], check=True, cwd="dbt")

    panel = attribution.load_campaign_panel(client, campaign_id)
    n_exposed = sum(1 for s in panel if s.group == "exposed")
    log.info("loaded panel: %d exposed, %d total stores", n_exposed, len(panel))

    if n_exposed >= settings.vertex_store_threshold:
        job = vertex.submit_lift_job(campaign_id)
        log.info("large campaign -> Vertex AI custom job submitted: %s", job)
        return

    result = estimate_lift(panel, flight_days=flight_days)
    log.info(
        "lift %.1f%% (95%% CI %.1f%%..%.1f%%) p=%.3f incremental €%.0f",
        result.relative_lift * 100,
        result.ci_low * 100,
        result.ci_high * 100,
        result.p_value,
        result.incremental_total,
    )
    attribution.write_result(client, campaign_id, result)


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure campaign incremental lift.")
    parser.add_argument("--campaign-id", required=True)
    parser.add_argument("--flight-days", type=int, required=True)
    parser.add_argument("--no-build", action="store_true", help="skip dbt build")
    args = parser.parse_args()
    measure(args.campaign_id, args.flight_days, build=not args.no_build)


if __name__ == "__main__":
    main()
