"""Submit the synthetic-control lift model as a Vertex AI custom job.

The local difference-in-differences estimator in `lift.py` is enough for most
campaigns. When a campaign spans thousands of stores and we want a learned
counterfactual (a Bayesian structural time-series / synthetic control), we run it
on Vertex AI instead — same inputs, heavier model, off the critical path.
"""
from __future__ import annotations

from google.cloud import aiplatform

from liftloop.config import settings


def submit_lift_job(campaign_id: str) -> str:
    """Kick off the containerised lift model on Vertex AI. Returns the job resource name."""
    aiplatform.init(
        project=settings.project_id,
        location=settings.vertex_region,
        staging_bucket=settings.staging_bucket,
    )
    job = aiplatform.CustomContainerTrainingJob(
        display_name=f"liftloop-{campaign_id}",
        container_uri=settings.lift_model_image,
    )
    job.run(
        args=[
            f"--campaign-id={campaign_id}",
            f"--bq-dataset={settings.marts_dataset}",
        ],
        replica_count=1,
        machine_type="n1-standard-8",
        sync=False,  # fire-and-forget; the job writes its result back to BigQuery
    )
    return job.resource_name
