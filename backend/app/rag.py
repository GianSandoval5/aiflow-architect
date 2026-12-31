import math
from collections import Counter
import re

def tokens(text):
    return Counter(re.findall(r"\w+", text.lower()))

def retrieve(query, documents, limit=3):
    q = tokens(query)
    ranked = []
    for doc in documents:
        d = tokens(doc["text"])
        denom = math.sqrt(sum(v*v for v in q.values()) * sum(v*v for v in d.values()))
        score = sum(v*d[k] for k,v in q.items()) / denom if denom else 0
        if score > 0:
            ranked.append({**doc, "score": score})
    return sorted(ranked, key=lambda item: item["score"], reverse=True)[:limit]
