from io import BytesIO
from unittest.mock import AsyncMock, Mock, patch

import httpx
import jwt
import psycopg
import pytest
from app.documents import chunks, extract
from app.main import MAX_UPLOAD, app
from app.rag import retrieve
from fastapi.testclient import TestClient
from pypdf import PdfWriter

SECRET = "jwt-test-only-" + "x" * 32
MODEL = [1.0] + [0.0] * 767
V1 = "/api/v1/"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", SECRET)
    monkeypatch.setenv("AIFLOW_ADMIN_PASSWORD", "admin-example")
    monkeypatch.setenv("AIFLOW_ANALYST_PASSWORD", "analyst-example")
    with TestClient(app) as c:
        yield c


def headers(client, role):
    r = client.post(
        V1 + "auth/login", json={"username": role, "password": role + "-example"}
    )
    assert r.status_code == 200 and r.json()["role"] == role
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def upload(client, data, name="a.txt", role="admin"):
    return client.post(
        V1 + "documents/upload",
        headers=headers(client, role),
        files={"file": (name, data)},
    )


def test_roles(client):
    assert (
        client.post(
            V1 + "auth/login", json={"username": "admin", "password": "wrong"}
        ).status_code
        == 401
    )
    auth = headers(client, "analyst")
    assert (
        client.post(
            V1 + "documents", headers=auth, json={"id": "doc", "text": "data"}
        ).status_code
        == 403
    )
    assert upload(client, b"hello", role="analyst").status_code == 403
    assert (
        client.post(
            V1 + "agents/run", headers=auth, json={"role": "other", "prompt": "ok"}
        ).status_code
        == 422
    )
    assert (
        client.post(V1 + "chat", headers=auth, json={"prompt": "   "}).status_code
        == 422
    )


def test_missing_secret(client, monkeypatch):
    monkeypatch.delenv("JWT_SECRET")
    assert (
        client.post(
            V1 + "auth/login", json={"username": "admin", "password": "admin-example"}
        ).status_code
        == 503
    )


def test_expired_token(client):
    token = jwt.encode(
        {"exp": 1, "role": "analyst", "sub": "analyst"}, SECRET, algorithm="HS256"
    )
    r = client.post(
        V1 + "chat", headers={"Authorization": f"Bearer {token}"}, json={"prompt": "hi"}
    )
    assert r.status_code == 401


def test_no_duplicate_tail():
    assert chunks("x" * 1800) == ["x" * 1800]
    assert list(map(len, chunks("x" * 3400))) == [1800, 1800]
    with pytest.raises(ValueError):
        chunks("test", 2, 2)


def test_language():
    source = [{"id": "A", "text": "La gestión de pagos"}]
    assert retrieve("¿Cuál es la capital de Francia?", source) == []
    assert retrieve("the and", source) == []
    assert retrieve("gestion", source)[0]["id"] == "A"


@pytest.mark.parametrize(
    "filename,body",
    [
        ("blank.txt", b"   "),
        ("null.txt", b"a\x00b"),
        ("broken.txt", b"\xff"),
        ("a.txt", b"x" * 160201),
        ("wrong.pdf", b"not a PDF"),
        ("a.csv", b"1,2"),
    ],
    ids=["blank", "null", "encoding", "too_long", "invalid_pdf", "unsupported"],
)
def test_invalid_upload(client, filename, body):
    assert upload(client, body, filename).status_code == 422


def test_upload_too_large(client):
    assert upload(client, b"a" * (MAX_UPLOAD + 1)).status_code == 413


def test_pdf_limits():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    data = BytesIO()
    writer.write(data)
    assert not extract("blank.PDF", data.getvalue()).strip()
    for _ in range(100):
        writer.add_blank_page(width=200, height=200)
    data = BytesIO()
    writer.write(data)
    with pytest.raises(ValueError, match="page limit"):
        extract("large.pdf", data.getvalue())


def test_upload_saves_once(client):
    with (
        patch("app.provider.post", return_value={"embeddings": [MODEL, MODEL]}) as post,
        patch("app.vector.save_many") as save,
    ):
        r = upload(client, b"a" * 1801)
        assert r.status_code == 201 and r.json()["chunks"] == 2
        assert len(post.call_args.args[1]["input"]) == 2
        save.assert_called_once()
        assert [row[0] for row in save.call_args.args[0]] == [
            r.json()["id"] + ":" + str(i) for i in range(2)
        ]


def test_batch_failure_never_writes(client):
    with (
        patch(
            "app.provider.post",
            side_effect=[
                {"embeddings": [MODEL] * 16},
                httpx.ReadTimeout("unavailable"),
            ],
        ) as post,
        patch("app.vector.save_many") as save,
    ):
        assert upload(client, b"a" * 27000).status_code == 503
        assert post.await_count == 2
        save.assert_not_called()


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"embeddings": []},
        {"embeddings": [[0] * 768]},
        {"embeddings": [[1]]},
        {"embeddings": [["oops"] * 768]},
    ],
)
def test_provider_contract(client, payload):
    with patch("app.provider.post", return_value=payload):
        assert upload(client, b"example").status_code == 503


def test_no_matches_skip_llm(client):
    auth = headers(client, "analyst")
    with (
        patch("app.vector.embed", return_value=MODEL),
        patch(
            "app.vector.search",
            side_effect=[[], [{"id": "a", "text": "La lista de usuarios"}]],
        ),
        patch("app.provider.complete") as llm,
    ):
        for _ in range(2):
            r = client.post(
                V1 + "knowledge/query",
                headers=auth,
                json={"prompt": "¿Cuál es la capital de Francia?"},
            )
            assert r.status_code == 200 and r.json()["sources"] == []
        llm.assert_not_called()


def test_knowledge_sources(client):
    auth = headers(client, "analyst")
    docs = [{"id": str(i), "text": "pagos"} for i in range(12)]
    with (
        patch("app.vector.embed", return_value=MODEL),
        patch("app.vector.search", return_value=docs),
        patch("app.provider.complete", return_value="respuesta"),
    ):
        r = client.post(V1 + "knowledge/query", headers=auth, json={"prompt": "pagos"})
        assert r.json()["answer"] == "respuesta"
        assert [d["id"] for d in r.json()["sources"]] == ["0", "1", "2"]
        assert r.json()["sources"][0]["excerpt"] == "pagos"


@pytest.mark.parametrize("role", ["architecture", "security", "research"])
def test_agent_routes(client, role):
    with patch(
        "app.provider.post", return_value={"message": {"content": "demo"}}
    ) as post:
        r = client.post(
            V1 + "agents/run",
            headers=headers(client, "analyst"),
            json={"role": role, "prompt": "test"},
        )
        assert r.json() == {"answer": "demo", "agent": role}
        assert post.call_args.args[1]["messages"][0]["role"] == "system"


@pytest.mark.parametrize(
    "endpoint,body",
    [
        ("chat", {}),
        ("agents/run", {"role": "research"}),
        ("rag/query", {"documents": [{"id": "guide", "text": "Spark"}]}),
    ],
)
def test_invalid_chat_answer(client, endpoint, body):
    with patch("app.provider.post", return_value={"message": None}):
        assert (
            client.post(
                V1 + endpoint,
                headers=headers(client, "admin"),
                json={"prompt": "Spark", **body},
            ).status_code
            == 502
        )


def test_chat_http(client):
    with patch("app.provider.httpx.AsyncClient") as http:
        response = http.return_value.__aenter__.return_value.post = AsyncMock()
        response.return_value = Mock()
        response.return_value.json.return_value = {"message": {"content": "ok"}}
        assert (
            client.post(
                V1 + "chat",
                headers=headers(client, "analyst"),
                json={"prompt": "pregunta"},
            ).json()["answer"]
            == "ok"
        )
        response.return_value.json.return_value = []
        assert (
            client.post(
                V1 + "chat", headers=headers(client, "analyst"), json={"prompt": "otra"}
            ).status_code
            == 502
        )


def test_document_upsert_and_database_failure(client):
    with (
        patch("app.vector.embed", return_value=MODEL),
        patch("app.vector.connect") as conn,
    ):
        auth = headers(client, "admin")
        data = {"id": "book", "text": "example"}
        assert client.post(V1 + "documents", headers=auth, json=data).status_code == 201
        conn.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value.executemany.assert_called_once()
        conn.side_effect = psycopg.OperationalError()
        assert client.post(V1 + "documents", headers=auth, json=data).status_code == 503
        assert (
            client.post(
                V1 + "knowledge/query", headers=auth, json={"prompt": "example"}
            ).status_code
            == 503
        )


def test_metrics_and_no_secret_labels(client):
    client.get("/health")
    metrics = client.get("/metrics").text
    assert 'route="/health"' in metrics and SECRET not in metrics


def test_one_page_pdf_ingestion(client):
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 11 Tf 10 200 Td (Horario de pagos 18:30) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    buf = BytesIO()
    writer.write(buf)
    with (
        patch("app.provider.post", return_value={"embeddings": [MODEL]}),
        patch("app.vector.save_many") as save,
    ):
        assert upload(client, buf.getvalue(), "horario.pdf").status_code == 201
        assert "Horario de pagos 18:30" in save.call_args.args[0][0][1]


def test_unknown_source_number_removed(client):
    with patch("app.provider.complete", return_value="Dato [1] [2].") as complete:
        result = client.post(
            V1 + "rag/query",
            headers=headers(client, "analyst"),
            json={"prompt": "hora", "documents": [{"id": "a", "text": "hora de Lima"}]},
        )
        assert result.json()["answer"] == "Dato [1]."
        assert complete.call_args.kwargs["grounded"] is True


def test_optional_tracing_keeps_chat_provider():
    import os
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-c",
            "from app import main; assert callable(main.provider.complete); assert main.trace_provider",
        ],
        env={**os.environ, "OTEL_EXPORTER_OTLP_ENDPOINT": "http://127.0.0.1:4318"},
        check=True,
        timeout=25,
    )
