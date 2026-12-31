import os
import httpx
import psycopg
from pgvector.psycopg import register_vector

async def embed(text):
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(os.getenv("OLLAMA_URL", "http://ollama:11434") + "/api/embed", json={"model": "nomic-embed-text", "input": text})
        response.raise_for_status()
        return response.json()["embeddings"][0]

def connect():
    conn = psycopg.connect(os.environ["DATABASE_URL"])
    register_vector(conn)
    return conn

def save(document_id, text, vector):
    with connect() as conn:
        conn.execute("INSERT INTO documents (id, content, embedding) VALUES (%s, %s, %s::vector) ON CONFLICT (id) DO UPDATE SET content=EXCLUDED.content, embedding=EXCLUDED.embedding", (document_id, text, str(vector)))

def search(vector):
    with connect() as conn:
        return [{"id": row[0], "text": row[1], "distance": row[2]} for row in conn.execute("SELECT id, content, embedding <=> %s::vector AS distance FROM documents ORDER BY distance LIMIT 3", (str(vector),))]
