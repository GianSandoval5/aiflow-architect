from app.documents import chunks, extract


def test_txt():
    assert extract("sample.txt", b"hello") == "hello"


def test_overlap():
    assert chunks("abcdefgh", 4, 1) == ["abcd", "defg", "gh"]
