# AIFlow Architect

Enterprise Generative AI, RAG and Multi-Agent Platform.

## Local MVP
FastAPI + Ollama. Local-only API; no authentication yet. RAG, agents, frontend and governance are planned.

From the repository root:

```sh
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2
```

Open http://localhost:8000/docs to test the chat endpoint. To restart without rebuilding: `docker compose up -d --no-build`.

Tests (from backend): `python -m pytest` after installing requirements.

## Author
[Gian Sandoval](https://github.com/GianSandoval5)
