# AIFlow Architect

Enterprise Generative AI, RAG and Multi-Agent Platform.

## Local MVP
FastAPI, Ollama, PostgreSQL/pgvector and Next.js. Includes document ingestion, lexical/vector retrieval and specialist agent routing. Local development only; authentication and governance are pending.

From the repository root:

```sh
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2
docker compose exec ollama ollama pull nomic-embed-text
```

Open http://localhost:3000 for the web workspace. Open http://localhost:8000/docs to test the chat endpoint. To restart without rebuilding: `docker compose up -d --no-build`.

Tests (from backend): `python -m pytest` after installing requirements.

## Author
[Gian Sandoval](https://github.com/GianSandoval5)
