"""Pull the per-store pre/flight sales panel for a campaign from BigQuery."""
from __future__ import annotations

from google.cloud import bigquery

from liftloop.config import settings
from liftloop.lift import StorePeriodSales


def load_campaign_panel(client: bigquery.Client, campaign_id: str) -> list[StorePeriodSales]:
    """Read the exposed/control panel produced by the dbt `campaign_lift` model."""
    query = f"""
        SELECT
            store_id,
            group_name              AS `group`,
            pre_avg_daily_sales     AS pre_sales,
            flight_avg_daily_sales  AS flight_sales
        FROM `{settings.project_id}.{settings.marts_dataset}.campaign_lift`
        WHERE campaign_id = @campaign_id
    """
    job = client.query(
        query,
        job_config=bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("campaign_id", "STRING", campaign_id)
            ]
        ),
    )
    return [StorePeriodSales(**dict(row)) for row in job.result()]


def write_result(client: bigquery.Client, campaign_id: str, result) -> None:
    """Persist the lift result so the delivery side and dashboards can read it."""
    table_id = f"{settings.project_id}.{settings.marts_dataset}.campaign_lift_result"
    row = {
        "campaign_id": campaign_id,
        "relative_lift": result.relative_lift,
        "incremental_total_eur": result.incremental_total,
        "ci_low": result.ci_low,
        "ci_high": result.ci_high,
        "p_value": result.p_value,
        "is_significant": result.is_significant,
        "n_exposed": result.n_exposed,
        "n_control": result.n_control,
    }
    client.insert_rows_json(table_id, [row])
