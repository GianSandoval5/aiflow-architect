# Kubernetes deployment baseline

The chart deploys API and web workloads as internal services. Use one release per namespace because the API service is named api to match the frontend build-time proxy. Build and publish both images first. Supply a PostgreSQL database with pgvector and initialize it using infra/postgres/init.sql. Supply an Ollama service with llama3.2 and nomic-embed-text already pulled. Create the existingSecret with DATABASE_URL, JWT_SECRET, AIFLOW_ADMIN_PASSWORD and AIFLOW_ANALYST_PASSWORD using your approved secret management workflow.

From a new terminal in the repository root:

    helm lint infra/helm/aiflow
    helm template aiflow infra/helm/aiflow

After configuring images, secrets and dependencies, deploy with helm upgrade --install using your environment-specific values. HPA requires Metrics Server. Ingress, TLS, external secrets and network policies are not included yet.
