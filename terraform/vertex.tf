# Supporting infra for the Vertex AI lift model. The custom job itself is
# submitted at run time (see src/liftloop/vertex.py); Terraform provisions the
# durable resources it needs: a staging bucket, an image repo, and a least-
# privilege runner identity.

resource "google_storage_bucket" "vertex_staging" {
  name                        = "${var.project_id}-vertex"
  location                    = var.location
  uniform_bucket_level_access = true
  force_destroy               = false
}

resource "google_artifact_registry_repository" "lift_models" {
  repository_id = "liftloop"
  location      = var.region
  format        = "DOCKER"
  description   = "Container images for the synthetic-control lift model."
}

resource "google_service_account" "lift_runner" {
  account_id   = "liftloop-vertex"
  display_name = "LiftLoop Vertex job runner"
}

# The job reads the campaign panel and writes its result back to BigQuery.
resource "google_project_iam_member" "runner_bq_data" {
  project = var.project_id
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.lift_runner.email}"
}

resource "google_project_iam_member" "runner_bq_jobs" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.lift_runner.email}"
}
