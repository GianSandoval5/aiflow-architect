from unittest.mock import patch

from app.vector import search


def test_search_maps_results():
    with patch("app.vector.connect") as connect:
        connect.return_value.__enter__.return_value.execute.return_value = [
            ("a", "text", 0.1)
        ]
        assert search([0.1])[0]["id"] == "a"
