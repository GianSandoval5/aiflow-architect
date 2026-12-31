# AIFlow Architect

Enterprise Generative AI, RAG and Multi-Agent Platform.

## Local MVP
FastAPI, Ollama, PostgreSQL/pgvector and Next.js. Includes document ingestion, lexical/vector retrieval and specialist agent routing. Local development only; local JWT authentication is available; production identity and governance are pending.

From the repository root:

```sh
cp .env.example .env
# Edit .env: set JWT_SECRET (at least 32 characters) and both passwords.
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2
docker compose exec ollama ollama pull nomic-embed-text
```

Open http://localhost:3000 for the web workspace. Open http://localhost:8000/docs to test the chat endpoint. To restart without rebuilding: `docker compose up -d --no-build`.

Tests (from backend): `python -m pytest` after installing requirements.

## Author
[Gian Sandoval](https://github.com/GianSandoval5)
