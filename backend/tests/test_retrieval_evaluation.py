from app.rag import retrieve


def test_retrieval_recall_at_three():
    documents = [
        {"id": "db", "text": "PostgreSQL pgvector stores embeddings"},
        {"id": "auth", "text": "JWT authenticates users"},
        {"id": "monitor", "text": "Prometheus collects metrics"},
        {"id": "deploy", "text": "Helm deploys Kubernetes workloads"},
    ]
    cases = [
        ("PostgreSQL embeddings", "db"),
        ("JWT users", "auth"),
        ("Prometheus metrics", "monitor"),
        ("Helm Kubernetes", "deploy"),
    ]
    hits = sum(
        any(item["id"] == expected for item in retrieve(query, documents, limit=3))
        for query, expected in cases
    )
    assert hits / len(cases) == 1.0


def test_unrelated_query_abstains():
    assert not retrieve("banana", [{"id": "db", "text": "PostgreSQL embeddings"}])
