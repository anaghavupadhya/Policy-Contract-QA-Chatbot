import io
import re
import requests
import numpy as np
import faiss
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
OLLAMA_URL = "http://localhost:11434"

# The embedding model is loaded once per Python process.
_embedding_model = None

def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer(DEFAULT_EMBEDDING_MODEL)
    return _embedding_model

def extract_pdf_pages(uploaded_file):
    """Return one record per non-empty PDF page, preserving 1-based page numbers."""
    data = uploaded_file.getvalue()
    reader = PdfReader(io.BytesIO(data))
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        if text:
            pages.append({"filename": uploaded_file.name, "page": page_number, "text": text})
    return pages

def split_into_chunks(text, chunk_words=350, overlap_words=55):
    """Split text into overlapping word-based chunks."""
    words = text.split()
    if not words:
        return []
    step = max(1, chunk_words - overlap_words)
    chunks = []
    for start in range(0, len(words), step):
        piece = " ".join(words[start:start + chunk_words]).strip()
        if piece:
            chunks.append(piece)
        if start + chunk_words >= len(words):
            break
    return chunks

def build_index(uploaded_files):
    all_chunks = []
    for uploaded_file in uploaded_files:
        pages = extract_pdf_pages(uploaded_file)
        if not pages:
            raise ValueError(f"No extractable text found in {uploaded_file.name}. It may be a scanned PDF; OCR is not included.")
        for page_record in pages:
            for chunk in split_into_chunks(page_record["text"]):
                all_chunks.append({
                    "filename": page_record["filename"],
                    "page": page_record["page"],
                    "text": chunk
                })
    if not all_chunks:
        raise ValueError("No text chunks were created.")
    model = get_embedding_model()
    texts = [item["text"] for item in all_chunks]
    vectors = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False).astype("float32")
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return {"index": index, "chunks": all_chunks}

def retrieve(question, index_data, top_k=5, min_score=0.28):
    model = get_embedding_model()
    query_vector = model.encode([question], convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False).astype("float32")
    scores, positions = index_data["index"].search(query_vector, min(top_k, len(index_data["chunks"])))
    results = []
    for score, position in zip(scores[0], positions[0]):
        if position >= 0 and float(score) >= min_score:
            item = dict(index_data["chunks"][int(position)])
            item["score"] = float(score)
            results.append(item)
    return results

def check_ollama():
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=4)
        response.raise_for_status()
        return True, "Ollama is running. Make sure the selected model is pulled."
    except requests.RequestException:
        return False, "Ollama is not reachable. Install/start Ollama, then run: ollama pull llama3.2:3b"

def answer_question(question, index_data, ollama_model="llama3.2:3b"):
    sources = retrieve(question, index_data)
    if not sources:
        return {
            "answer": "**Not found in document.** I couldn't find a sufficiently relevant passage in the uploaded PDFs, so I won't guess.",
            "sources": []
        }
    context = "\n\n".join(
        f"[{i}] File: {s['filename']} | Page: {s['page']}\nPassage: {s['text']}"
        for i, s in enumerate(sources, start=1)
    )
    system_prompt = (
        "You are a careful document question-answering assistant. "
        "Answer ONLY using the supplied context passages. Do not use outside knowledge. "
        "If the context is insufficient, reply exactly: NOT_FOUND. "
        "Be concise and include source markers. Never invent facts or page references."
    )
    user_prompt = f"QUESTION:\n{question}\n\nCONTEXT PASSAGES:\n{context}\n\nReturn only the answer or NOT_FOUND."
    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": ollama_model,
                "stream": False,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "options": {"temperature": 0}
            },
            timeout=180
        )
        response.raise_for_status()
        answer = response.json()["message"]["content"].strip()
    except requests.RequestException as exc:
        return {
            "answer": f"**Ollama connection error.** Start Ollama and pull the selected model.\n\nTechnical detail: `{exc}`",
            "sources": sources
        }
    if "NOT_FOUND" in answer.upper():
        return {
            "answer": "**Not found in document.** The retrieved passages do not contain enough information.",
            "sources": []
        }
    cited = "\n\n**Sources:** " + "; ".join(f"{s['filename']} — page {s['page']}" for s in sources)
    return {"answer": answer + cited, "sources": sources}
