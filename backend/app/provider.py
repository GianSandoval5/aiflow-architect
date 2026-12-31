"""Boundary for local Ollama HTTP requests."""

import os

import httpx


async def post(route: str, payload: dict) -> dict:
    url = os.getenv("OLLAMA_URL", "http://ollama:11434").rstrip("/")
    async with httpx.AsyncClient(timeout=120, trust_env=False) as client:
        response = await client.post(url + route, json=payload)
        response.raise_for_status()
        body = response.json()
    if not isinstance(body, dict):
        raise ValueError("Expected a JSON object")
    return body


async def complete(messages: list[dict], *, grounded: bool = False) -> str:
    body = await post(
        "/api/chat",
        {
            "model": os.getenv("OLLAMA_MODEL", "llama3.2"),
            "messages": messages,
            "stream": False,
            **({"options": {"temperature": 0}} if grounded else {}),
        },
    )
    message = body.get("message")
    answer = message.get("content") if isinstance(message, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Missing model answer")
    return answer
