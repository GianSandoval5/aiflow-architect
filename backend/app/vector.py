import math
import os

import psycopg

from app import provider


async def embed_many(texts: list[str]) -> list[list[float]]:
    vectors = []
    for offset in range(0, len(texts), 16):
        batch = texts[offset : offset + 16]
        response = await provider.post(
            "/api/embed", {"model": "nomic-embed-text", "input": batch}
        )
        embeddings = response.get("embeddings")
        if not isinstance(embeddings, list) or len(embeddings) != len(batch):
            raise ValueError("Missing embeddings")
        for vector in embeddings:
            if (
                not isinstance(vector, list)
                or len(vector) != 768
                or not all(
                    type(x) in (float, int) and abs(x) <= 3.4e38 and math.isfinite(x)
                    for x in vector
                )
                or not any(vector)
            ):
                raise ValueError("Invalid embedding")
        vectors.extend(embeddings)
    return vectors


async def embed(text):
    return (await embed_many([text]))[0]


def connect():
    url = os.getenv("DATABASE_URL")
    if not url:
        raise ValueError("Database not configured")
    return psycopg.connect(url, connect_timeout=5)


def save_many(rows):
    # The connection commits only after every chunk succeeds.
    with connect() as conn, conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO documents (id,content,embedding) VALUES (%s,%s,%s::vector)
            ON CONFLICT (id) DO UPDATE SET content=EXCLUDED.content,embedding=EXCLUDED.embedding
        """,
            [(key, text, str(embedding)) for key, text, embedding in rows],
        )


def save(document_id, text, vector):
    save_many([(document_id, text, vector)])


def search(vector):
    with connect() as conn:
        return [
            {"id": row[0], "text": row[1], "distance": row[2]}
            for row in conn.execute(
                """
            SELECT id,content,embedding <=> %s::vector AS distance FROM documents
            ORDER BY distance,id LIMIT 12""",
                (str(vector),),
            )
        ]
