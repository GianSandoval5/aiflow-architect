"""HTTP smoke test against real containers, with a deterministic model stub."""

import json
import time
import urllib.error
import urllib.request


def call(path, data=None, token=None, expected=200, base="http://127.0.0.1:8000"):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(
        base + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            assert response.status == expected, (path, response.status)
            return response.read()
    except urllib.error.HTTPError as exc:
        assert exc.code == expected, (path, exc.code, exc.read())
        return exc.read()


for base, path in [
    ("http://127.0.0.1:8000", "/health"),
    ("http://127.0.0.1:3000", "/"),
]:
    for attempt in range(60):
        try:
            call(path, base=base)
            break
        except (OSError, AssertionError):
            if attempt == 59:
                raise
            time.sleep(2)

web = "http://127.0.0.1:3000"
call("/api/v1/chat", {"prompt": "hello"}, expected=401, base=web)


def login(role):
    return json.loads(
        call(
            "/api/v1/auth/login", {"username": role, "password": "ci-" + role}, base=web
        )
    )["access_token"]


admin, analyst = login("admin"), login("analyst")
doc = {"id": "smoke", "text": "AIFlow uses PostgreSQL for knowledge."}
call("/api/v1/documents", doc, analyst, 403)
call("/api/v1/documents", doc, admin, 201)
result = json.loads(
    call("/api/v1/knowledge/query", {"prompt": "PostgreSQL knowledge"}, analyst)
)
assert any(s["id"] == "smoke" for s in result["sources"]), result
assert json.loads(call("/api/v1/chat", {"prompt": "hello"}, analyst, base=web))[
    "answer"
]
assert (
    json.loads(
        call("/api/v1/agents/run", {"prompt": "review", "role": "security"}, analyst)
    )["agent"]
    == "security"
)
assert b"aiflow_http_requests_total" in call("/metrics")
print("Smoke checks passed")
