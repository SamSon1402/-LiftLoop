output "vertex_staging_bucket" {
  description = "GCS bucket used for Vertex AI job staging."
  value       = google_storage_bucket.vertex_staging.url
}

output "lift_model_repo" {
  description = "Artifact Registry repo for the lift model image."
  value       = google_artifact_registry_repository.lift_models.name
}
