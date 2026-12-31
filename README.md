# AIFlow Architect

**Generative AI · Retrieval-Augmented Generation · Specialist Agents · Cloud Architecture**

[![AIFlow CI](https://github.com/GianSandoval5/aiflow-architect/actions/workflows/ci.yml/badge.svg)](https://github.com/GianSandoval5/aiflow-architect/actions/workflows/ci.yml)

A full-stack reference implementation for enterprise AI architecture, designed for local experimentation and cloud deployment planning. Not a production-certified service.

## Architecture

```mermaid
flowchart LR
  U[User] --> W[Next.js]
  W --> A[FastAPI / JWT RBAC]
  A --> R[RAG retrieval]
  A --> S[Specialist router]
  A --> O[Ollama]
  R --> P[(PostgreSQL pgvector)]
  R --> O
  S --> O
  M[Prometheus] --> A
  G[Grafana] --> M
```

## Technology and capabilities

| Layer | Implementation |
|---|---|
| Web | Next.js, React, TypeScript |
| API | Python, FastAPI, OpenAPI |
| AI | Ollama, Llama 3.2, nomic-embed-text |
| Retrieval | Lexical cosine ranking and pgvector candidate retrieval |
| Documents | PDF/TXT extraction, overlapping chunks |
| Agents | Architecture, security and research specialists via native Python routing |
| Security | JWT, admin/analyst RBAC |
| Observability | Prometheus, Grafana, optional OTLP traces |
| Infrastructure | Docker Compose, Helm, Terraform Azure AKS/ACR baseline |
| Quality | Pytest, HTTP integration smoke tests, dependency audits, Trivy |

## Quick start

Prerequisites: Git, Docker Engine or Docker Desktop with Compose v2, and sufficient memory and disk space for local models.

Open a new terminal in your preferred projects directory:

```sh
git clone https://github.com/GianSandoval5/aiflow-architect.git
cd aiflow-architect
cp .env.example .env
```

Edit .env and set JWT_SECRET to a random secret of at least 32 characters, plus distinct strong admin and analyst passwords. Set GRAFANA_PASSWORD as well. Never commit secrets.

In the same terminal, from the repository root:

```sh
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2
docker compose exec ollama ollama pull nomic-embed-text
```

| Service | Local URL |
|---|---|
| Workspace | http://localhost:3000 |
| Swagger | http://localhost:8000/docs |
| Health | http://localhost:8000/health |
| Metrics | http://localhost:8000/metrics |
| Grafana | http://localhost:3001 |
| Prometheus | http://localhost:9090 |

Sign in as admin to upload a PDF or TXT, then use Knowledge mode to ask questions. Analyst accounts can query but cannot ingest documents.

From the same terminal at the repository root, restart without rebuilding:

```sh
docker compose up -d --no-build
```

Stop with `docker compose down`. Adding `-v` deletes persisted database and model volumes.

## API reference

| Method | Path | Access |
|---|---|---|
| GET | /health | Public |
| GET | /metrics | Local monitoring |
| POST | /api/v1/auth/login | Public |
| POST | /api/v1/chat | Authenticated |
| POST | /api/v1/rag/query | Authenticated |
| POST | /api/v1/knowledge/query | Authenticated |
| POST | /api/v1/documents | Admin |
| POST | /api/v1/documents/upload | Admin |
| POST | /api/v1/agents/run | Authenticated |

## Architectural decisions

- ADR-001: local Ollama avoids mandatory external model credentials; model quality and hardware capacity vary.
- ADR-002: pgvector keeps embeddings and text together; lexical reranking currently filters vector candidates.
- ADR-003: native specialist routing replaces LangGraph temporarily due to dependency audit findings; collaborative orchestration remains future work.
- ADR-004: JWT and environment-based roles are a local baseline, not enterprise identity.
- ADR-005: CI blocks high and critical container findings; cloud provisioning and image publishing are not automatic.

## Testing and operations

CI runs backend tests and coverage, frontend build, dependency audits, infrastructure validation, image scanning and HTTP smoke tests. Smoke tests use a deterministic model stub, not a real LLM quality benchmark.

See [Actions](https://github.com/GianSandoval5/aiflow-architect/actions) for actual run status.

- [AI governance and evaluation](docs/ai-governance.md)
- [Azure Terraform](infra/terraform/README.md)
- [Kubernetes Helm](infra/helm/README.md)

## Limitations and roadmap

Real-model evaluation, browser E2E tests, tenant isolation, enterprise identity, atomic ingestion, OCR, audit trails, token/cost metrics, collaborative agents and production cloud data services remain pending. Azure infrastructure has not been deployed or cost-validated. Do not expose the local stack to the public internet.

## Author

**Gian Sandoval** — Software Architecture & Engineering

[GitHub](https://github.com/GianSandoval5)
