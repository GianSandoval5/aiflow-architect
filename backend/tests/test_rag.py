from app.rag import retrieve


def test_retrieve():
    docs = [{"id": "1", "text": "Azure cloud"}, {"id": "2", "text": "Python code"}]
    assert retrieve("Azure", docs)[0]["id"] == "1"


def test_no_match():
    assert retrieve("unknown", [{"id": "1", "text": "Azure"}]) == []
