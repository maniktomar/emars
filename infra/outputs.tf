output "backend_url" {
  value       = google_cloud_run_v2_service.backend.uri
  description = "Cloud Run URL for the EMARS backend."
}

output "artifact_repository" {
  value       = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.backend.repository_id}"
  description = "Artifact Registry path to push the backend image to."
}

output "runtime_service_account" {
  value       = google_service_account.runtime.email
  description = "Service account the Cloud Run revision runs as."
}

output "llm_credentials_secret" {
  value       = google_secret_manager_secret.llm_credentials.secret_id
  description = "Secret Manager secret mounted into the container as LLM_CREDENTIALS."
}
