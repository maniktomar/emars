<div align="center">

# EMARS

[![Typing SVG](https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=28&pause=1000&color=E17055&center=true&vCenter=true&width=760&lines=Enterprise+Multi-Agent+Support;RAG+%2B+ReAct+%2B+Critic;FastAPI+and+Next.js;OpenTelemetry+Tracing)](https://git.io/typing-svg)

**Enterprise Multi-Agent Resolution System: an AI support copilot for IT and HR requests, with retrieval, tool actions, and a critic reviewing every answer.**

![stack](https://img.shields.io/badge/stack-FastAPI+%2B+Next.js-000000?style=for-the-badge&logo=nextdotjs) ![agents](https://img.shields.io/badge/agents-router+rag+action+critic-e17055?style=for-the-badge&logo=probot) ![tests](https://img.shields.io/badge/tests-21+passing-00b894?style=for-the-badge&logo=pytest) ![cloud](https://img.shields.io/badge/cloud-GCP+Cloud+Run-4285f4?style=for-the-badge&logo=googlecloud)

</div>

---

Enterprise Multi-Agent Resolution System is a demo-ready AI support copilot for IT and HR employee requests.

It combines a FastAPI backend, a Next.js frontend, a retrieval engine over curated enterprise articles, a ReAct-style action agent, a critic agent, and OpenTelemetry tracing.

## Local Run

Backend:

```powershell
cd emars\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DEMO_MODE="true"
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Frontend:

```powershell
cd emars\frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

## API

- `GET /health`
- `POST /api/chat`

Example:

```json
{
  "message": "How do I request parental leave?",
  "employee_id": "E-1024"
}
```

## Structure

```text
emars/
├── backend/          # FastAPI, agents, RAG, tracing, tests
├── frontend/         # Next.js app router UI
├── infra/            # Terraform for Cloud Run, Artifact Registry, Secret Manager, IAM
└── Dockerfile        # Backend Cloud Run image
```

## Tests

```powershell
cd emars\backend
.\.venv\Scripts\Activate.ps1
pytest -q
```

21 tests cover routing between the RAG and action paths, TF-IDF retrieval and ranking,
grounded-answer behaviour when nothing is retrieved, the ReAct action trace and its stable
case reference, critic scoring penalties, the orchestrator pipeline, and both API endpoints.

GitHub Actions runs the backend tests, a production frontend build, and `terraform validate`
on every push. See [.github/workflows/ci.yml](.github/workflows/ci.yml).

## Deployment Notes

The Terraform in `infra/` provisions:

- Artifact Registry repository for the backend image.
- Cloud Run v2 service running as a dedicated runtime service account.
- Secret Manager secret for provider credentials, mounted into the container as
  `LLM_CREDENTIALS` rather than baked into the image, with a matching `secretAccessor` binding.
- Cloud Build trigger that builds, pushes, and deploys on pushes to `main`. It is disabled
  by default (`enable_cloud_build_trigger = false`) because it needs the GitHub repository
  connected to Cloud Build first.
- Runtime service account with minimal project log/trace permissions.

Set `demo_mode = false` and wire real Vertex AI/Gemini credentials before production use.

Note: `google_cloud_run_v2_service_iam_member` grants `roles/run.invoker` to `allUsers`,
which makes the demo service publicly reachable. Restrict that member before deploying
anything non-demo.
