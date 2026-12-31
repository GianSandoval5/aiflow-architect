"""Execute inside the CI API container against the disposable pgvector database."""

import os
from uuid import uuid4

import httpx
import psycopg
from app import vector

assert os.getenv("AIFLOW_SIMULATION") == "1"
first, second = str(uuid4()), str(uuid4())
with vector.connect() as db:
    before = db.execute("SELECT count(*) FROM documents").fetchone()[0]
try:
    vector.save_many(
        [(first, "valid", [1.0] * 768), (second, "wrong dimension", [0.5])]
    )
except psycopg.DataError:
    pass
else:
    raise AssertionError("pgvector failed to reject wrong dimension")

with httpx.Client(
    base_url="http://127.0.0.1:8000/api/v1/", trust_env=False, timeout=40
) as client:
    token = client.post(
        "auth/login",
        json={"username": "admin", "password": os.environ["AIFLOW_ADMIN_PASSWORD"]},
    ).json()["access_token"]
    client.headers["Authorization"] = "Bearer " + token
    data = b"A" * 26000 + b"FAIL_BATCH_FOR_TEST"
    result = client.post(
        "documents/upload", files={"file": ("retry.txt", data, "text/plain")}
    )
    assert result.status_code == 503, result.status_code
    with vector.connect() as db:
        assert db.execute("SELECT count(*) FROM documents").fetchone()[0] == before
    upload = client.post(
        "documents/upload", files={"file": ("retry.txt", b"A" * 26000, "text/plain")}
    )
    assert upload.status_code == 201 and upload.json()["chunks"] == 17
    with vector.connect() as db:
        assert (
            db.execute(
                "SELECT count(*) FROM documents WHERE id LIKE %s",
                (upload.json()["id"] + ":%",),
            ).fetchone()[0]
            == 17
        )
print(
    "OK: PostgreSQL rollback, failed second embedding batch, zero partial rows, 17 chunks on retry"
)
