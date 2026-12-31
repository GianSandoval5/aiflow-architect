"""Opt-in check against live Ollama. Use a disposable database and synthetic data."""

import json
import os
from pathlib import Path
from time import monotonic

import httpx


def main():
    with httpx.Client(
        base_url=os.getenv("API_BASE", "http://127.0.0.1:8000/api/v1/").rstrip("/")
        + "/",
        timeout=150,
        trust_env=False,
    ) as api:

        def send(path, **kwargs):
            started = monotonic()
            response = api.post(path, **kwargs)
            response.raise_for_status()
            print(path, response.status_code, round(monotonic() - started, 2), "s")
            return response.json()

        def login(user):
            result = send(
                "auth/login",
                json={
                    "username": user,
                    "password": os.environ[f"AIFLOW_{user.upper()}_PASSWORD"],
                },
            )
            assert not result.get("simulation"), "Run against a real model"
            print("Model", result["model"])
            api.headers["Authorization"] = "Bearer " + result["access_token"]

        login("admin")
        txt = Path(__file__).resolve().parents[1] / "docs/examples/operaciones.txt"
        doc = send(
            "documents/upload",
            files={"file": (txt.name, txt.read_bytes(), "text/plain")},
        )
        login("analyst")
        result = send(
            "knowledge/query",
            json={
                "prompt": "¿A qué hora se concilian los pagos de Nébula? Responde en formato de 24 horas."
            },
        )
        assert any(s["id"] == doc["id"] + ":0" for s in result["sources"])
        print(
            json.dumps(
                {"answer": result["answer"], "source_count": len(result["sources"])},
                ensure_ascii=False,
            )
        )
        assert "18:30" in result["answer"]
        other = send(
            "knowledge/query", json={"prompt": "¿Cuál es la capital de Francia?"}
        )
        assert not other["sources"]
        print("Abstention", other["answer"])
        answer = send(
            "chat",
            json={"prompt": "Responde con una sola palabra. ¿Cuánto es dos más dos?"},
        )
        print("Chat", answer["answer"][:150])
        assert answer["answer"].strip()
        for role in ["research", "architecture", "security"]:
            result = send(
                "agents/run",
                json={
                    "role": role,
                    "prompt": "En una frase, ¿por qué usar permisos separados de lectura y escritura en una base de datos de pagos?",
                },
            )
            assert result["agent"] == role and result["answer"].strip()
            print(role, result["answer"][:200])


if __name__ == "__main__":
    main()
