resource "google_bigquery_dataset" "marts" {
  dataset_id    = "marts"
  friendly_name = "marts"
  description   = "Campaign measurement marts"
  location      = var.location

  labels = {
    platform = "rat"
    domain   = "measurement"
  }
}

# Append-only audit of every lift estimate so results are reproducible over time.
resource "google_bigquery_table" "campaign_lift_result" {
  dataset_id          = google_bigquery_dataset.marts.dataset_id
  table_id            = "campaign_lift_result"
  deletion_protection = true

  schema = jsonencode([
    { name = "campaign_id", type = "STRING", mode = "REQUIRED" },
    { name = "relative_lift", type = "FLOAT" },
    { name = "incremental_total_eur", type = "FLOAT" },
    { name = "ci_low", type = "FLOAT" },
    { name = "ci_high", type = "FLOAT" },
    { name = "p_value", type = "FLOAT" },
    { name = "is_significant", type = "BOOL" },
    { name = "n_exposed", type = "INTEGER" },
    { name = "n_control", type = "INTEGER" },
    { name = "measured_at", type = "TIMESTAMP", mode = "REQUIRED" },
  ])
}
