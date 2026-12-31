from app.main import app
from app.security import identity
from fastapi.testclient import TestClient

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_empty_prompt():
    app.dependency_overrides[identity] = lambda: {"role": "analyst"}
    try:
        assert client.post("/api/v1/chat", json={"prompt": ""}).status_code == 422
    finally:
        app.dependency_overrides.clear()
