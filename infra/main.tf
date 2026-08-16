terraform {
  required_version = ">= 1.6.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_service_account" "runtime" {
  account_id   = "emars-runtime"
  display_name = "EMARS Cloud Run runtime"
}

# Registry that backs the Cloud Run image. `var.image` should point at a tag in this
# repository, e.g. europe-west1-docker.pkg.dev/<project>/emars/emars-backend:<sha>.
resource "google_artifact_registry_repository" "backend" {
  location      = var.region
  repository_id = var.artifact_repository_id
  description   = "Container images for the EMARS backend."
  format        = "DOCKER"
}

resource "google_secret_manager_secret" "llm_credentials" {
  secret_id = "emars-llm-credentials"

  replication {
    auto {}
  }
}

# The runtime service account must be able to read the secret the container mounts.
resource "google_secret_manager_secret_iam_member" "runtime_secret_accessor" {
  secret_id = google_secret_manager_secret.llm_credentials.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.runtime.email}"
}

resource "google_cloud_run_v2_service" "backend" {
  name     = var.service_name
  location = var.region

  template {
    service_account = google_service_account.runtime.email

    containers {
      image = var.image

      ports {
        container_port = 8080
      }

      env {
        name  = "DEMO_MODE"
        value = tostring(var.demo_mode)
      }

      env {
        name  = "CORS_ORIGINS"
        value = var.cors_origins
      }

      # Provider credentials are injected from Secret Manager, never baked into the
      # image or set as a plaintext env value.
      env {
        name = "LLM_CREDENTIALS"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.llm_credentials.secret_id
            version = "latest"
          }
        }
      }
    }
  }

  depends_on = [google_secret_manager_secret_iam_member.runtime_secret_accessor]
}

# Cloud Build trigger placeholder: disabled by default because it needs a connected
# source repository. Set enable_cloud_build_trigger = true once the repo is linked.
resource "google_cloudbuild_trigger" "backend" {
  count    = var.enable_cloud_build_trigger ? 1 : 0
  name     = "emars-backend-deploy"
  location = var.region

  github {
    owner = var.github_owner
    name  = var.github_repository

    push {
      branch = "^main$"
    }
  }

  build {
    step {
      name = "gcr.io/cloud-builders/docker"
      args = [
        "build",
        "-t",
        "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.backend.repository_id}/${var.service_name}:$COMMIT_SHA",
        "-f",
        "Dockerfile",
        ".",
      ]
    }

    step {
      name = "gcr.io/cloud-builders/docker"
      args = [
        "push",
        "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.backend.repository_id}/${var.service_name}:$COMMIT_SHA",
      ]
    }

    step {
      name       = "gcr.io/google.com/cloudsdktool/cloud-sdk"
      entrypoint = "gcloud"
      args = [
        "run", "deploy", var.service_name,
        "--image", "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.backend.repository_id}/${var.service_name}:$COMMIT_SHA",
        "--region", var.region,
      ]
    }
  }
}

resource "google_cloud_run_v2_service_iam_member" "public_invoker" {
  project  = var.project_id
  location = google_cloud_run_v2_service.backend.location
  name     = google_cloud_run_v2_service.backend.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}

resource "google_project_iam_member" "trace_writer" {
  project = var.project_id
  role    = "roles/cloudtrace.agent"
  member  = "serviceAccount:${google_service_account.runtime.email}"
}

resource "google_project_iam_member" "log_writer" {
  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = "serviceAccount:${google_service_account.runtime.email}"
}
