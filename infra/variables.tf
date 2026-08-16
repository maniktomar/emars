variable "project_id" {
  type        = string
  description = "GCP project ID."
}

variable "region" {
  type        = string
  default     = "europe-west1"
  description = "GCP region for EMARS resources."
}

variable "service_name" {
  type        = string
  default     = "emars-backend"
  description = "Cloud Run service name."
}

variable "image" {
  type        = string
  description = "Container image URI for the EMARS backend, normally a tag in the Artifact Registry repository created here."
}

variable "artifact_repository_id" {
  type        = string
  default     = "emars"
  description = "Artifact Registry repository that holds the backend image."
}

variable "demo_mode" {
  type        = bool
  default     = true
  description = "Run the agents deterministically without calling a live model provider."
}

variable "cors_origins" {
  type        = string
  default     = "http://localhost:3000"
  description = "Comma-separated origins allowed to call the API."
}

variable "enable_cloud_build_trigger" {
  type        = bool
  default     = false
  description = "Create the Cloud Build trigger. Requires the GitHub repository to be connected to Cloud Build first."
}

variable "github_owner" {
  type        = string
  default     = ""
  description = "GitHub owner for the Cloud Build trigger. Only used when enable_cloud_build_trigger is true."
}

variable "github_repository" {
  type        = string
  default     = "emars"
  description = "GitHub repository name for the Cloud Build trigger."
}
