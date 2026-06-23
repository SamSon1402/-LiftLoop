"""Runtime configuration, loaded from environment / .env (pydantic-settings)."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LIFTLOOP_", env_file=".env")

    project_id: str = "mediaperf-rat-prod"
    location: str = "EU"
    marts_dataset: str = "marts"
    staging_dataset: str = "staging"

    # Vertex AI (scaled synthetic-control model)
    vertex_region: str = "europe-west1"
    staging_bucket: str = "gs://mediaperf-rat-vertex"
    lift_model_image: str = (
        "europe-docker.pkg.dev/mediaperf-rat-prod/liftloop/synthetic-control:latest"
    )

    # campaigns above this many exposed stores go to Vertex; smaller run locally
    vertex_store_threshold: int = 1500


settings = Settings()
