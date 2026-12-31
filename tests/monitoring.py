"""Check the provisioned Grafana dashboard, its data source, and Prometheus scraping."""

import base64
import json
import time
import urllib.request
from pathlib import Path

password = next(
    line.split("=", 1)[1]
    for line in Path(".env").read_text().splitlines()
    if line.startswith("GRAFANA_PASSWORD=")
)
auth = base64.b64encode(("admin:" + password).encode()).decode()


def get(path, grafana=False):
    req = urllib.request.Request(
        ("http://127.0.0.1:3001" if grafana else "http://127.0.0.1:9090") + path,
        headers={"Authorization": "Basic " + auth} if grafana else {},
    )
    with urllib.request.urlopen(req, timeout=5) as res:
        return json.load(res)


for attempt in range(36):
    try:
        dashboard = get("/api/dashboards/uid/aiflow-api", True)["dashboard"]
        assert len(dashboard["panels"]) == 3
        assert (
            get("/api/datasources/uid/aiflow-prometheus", True)["url"]
            == "http://prometheus:9090"
        )
        series = get("/api/v1/query?query=aiflow_http_requests_total")["data"]["result"]
        assert any(
            s["metric"].get("route") == "/api/v1/knowledge/query"
            and float(s["value"][1]) >= 1
            for s in series
        )
        print(
            "OK: Grafana 3 panels, provisioned data source and Prometheus RAG traffic"
        )
        break
    except (OSError, AssertionError, KeyError):
        if attempt == 35:
            raise
        time.sleep(2)
