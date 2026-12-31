from app.main import app
from fastapi.testclient import TestClient


def test_protected():
    assert (
        TestClient(app).post("/api/v1/chat", json={"prompt": "hello"}).status_code
        == 401
    )
