from io import BytesIO

from pypdf import PdfReader


def extract(filename, data):
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        if len(reader.pages) > 100:
            raise ValueError("PDF exceeds page limit")
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if filename.lower().endswith(".txt"):
        return data.decode("utf-8")
    raise ValueError("Unsupported format")


def chunks(text, size=1800, overlap=200):
    if not 0 <= overlap < size:
        raise ValueError("Invalid chunk settings")
    text = text.strip()
    parts = []
    for i in range(0, len(text), size - overlap):
        piece = text[i : i + size]
        if piece.strip():
            parts.append(piece)
        if i + size >= len(text):
            break
    return parts
