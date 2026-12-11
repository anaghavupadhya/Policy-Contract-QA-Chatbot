"""Lightweight, testable retrieval utilities for the Policy & Contract Q&A app."""
import re

STOPWORDS = {
    "the", "is", "are", "a", "an", "of", "to", "in", "and", "or", "for",
    "what", "when", "where", "how", "does", "do", "can", "i", "my", "on",
    "with", "by", "must", "which", "who", "why", "was", "were", "be",
    "it", "this", "that", "from", "about", "as", "at", "will",
}


def tokenize(text):
    """Normalize text to lowercase word tokens, excluding common stopwords."""
    return [
        word for word in re.findall(r"\b\w+\b", text.lower())
        if word not in STOPWORDS
    ]


def split_text(text, chunk_size=100, overlap=20):
    """Split text into overlapping word chunks."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0.")
    words = text.split()
    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        part = " ".join(words[start:start + chunk_size]).strip()
        if part:
            chunks.append(part)
        if start + chunk_size >= len(words):
            break
    return chunks


def retrieve(question, chunks, top_k=3, min_score=1):
    """Return the top matching chunks, ranked by distinct query-term overlap."""
    query_terms = set(tokenize(question))
    if not query_terms or not chunks:
        return []
    ranked = []
    for chunk in chunks:
        chunk_terms = set(tokenize(chunk["text"]))
        score = len(query_terms & chunk_terms)
        if score >= min_score:
            ranked.append((score, chunk))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[:top_k]
