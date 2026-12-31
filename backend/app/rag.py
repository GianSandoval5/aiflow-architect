"""Lexical reranking. The score is a cosine similarity, not a probability."""

import math
import re
import unicodedata
from collections import Counter

STOP = set(
    """a al ante bajo como con cual cuales cuando cuanto cuantos de del desde donde el ella en entre era es esta este esto ha hay la las le lo los me mi o para por que se si sin sobre su sus un una unas unos y
an and are as at be by can do does for from how i in is it of on or that the this to what when where which who why with""".split()
)


def tokens(text):
    normalized = unicodedata.normalize("NFD", text.casefold())
    clean = "".join(c for c in normalized if not unicodedata.combining(c))
    return Counter(t for t in re.findall(r"\w+", clean) if t not in STOP)


def retrieve(query, documents, limit=3):
    q = tokens(query)
    if not q:
        return []
    norm = math.sqrt(sum(v * v for v in q.values()))
    ranked = []
    for doc in documents:
        d = tokens(doc["text"])
        denom = norm * math.sqrt(sum(v * v for v in d.values()))
        score = sum(v * d[k] for k, v in q.items()) / denom if denom else 0
        if score > 0:
            ranked.append({**doc, "score": score})
    return sorted(ranked, key=lambda item: item["score"], reverse=True)[:limit]


def filter_references(answer: str, count: int) -> str:
    """Remove numeric references outside the supplied evidence, never invent one."""
    valid = {str(n) for n in range(1, count + 1)}
    return (
        re.sub(
            r"[ \t]*\[(\d+)\]",
            lambda m: m.group(0) if m.group(1) in valid else "",
            answer,
        ).strip()
        or "No encontré evidencia relevante en los documentos."
    )
