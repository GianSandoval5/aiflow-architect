from fastapi.testclient import TestClient
from app.main import app

def test_protected():
    assert TestClient(app).post("/api/v1/chat", json={"prompt":"hello"}).status_code == 401
