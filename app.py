import streamlit as st
import re
import io
from pypdf import PdfReader

st.set_page_config(page_title="Policy & Contract Q&A", page_icon="📄", layout="wide")
st.title("📄 Policy & Contract Q&A Chatbot")
st.write("Upload policy or contract PDFs and ask questions about their contents.")

if "chunks" not in st.session_state:
    st.session_state.chunks = []
if "history" not in st.session_state:
    st.session_state.history = []

def split_text(text, size=60):
    words = text.split()
    chunks = []
    for i in range(0, len(words), 45):
        chunk = " ".join(words[i:i + size])
        if chunk:
            chunks.append(chunk)
    return chunks

def find_answer(question, chunks):
    stopwords = {"the", "is", "are", "a", "an", "of", "to", "in", "and", "or", "for", "what", "when", "where", "how", "does", "do", "can", "i", "my", "on", "with", "by", "must"}
    terms = set(re.findall(r"\b\w+\b", question.lower())) - stopwords
    results = []
    for chunk in chunks:
        words = set(re.findall(r"\b\w+\b", chunk["text"].lower()))
        score = len(terms & words)
        if score > 0:
            results.append((score, chunk))
    results.sort(key=lambda x: x[0], reverse=True)
    return results[:1]

uploaded_files = st.file_uploader("Upload policy or contract PDF files", type=["pdf"], accept_multiple_files=True)

if st.button("Process Documents"):
    all_chunks = []
    if not uploaded_files:
        st.warning("Please upload at least one PDF.")
    else:
        with st.spinner("Processing documents..."):
            for file in uploaded_files:
                try:
                    reader = PdfReader(io.BytesIO(file.getvalue()))
                    for page_num, page in enumerate(reader.pages, start=1):
                        text = page.extract_text() or ""
                        for part in split_text(text):
                            all_chunks.append({"text": part, "file": file.name, "page": page_num})
                except Exception as e:
                    st.error(f"Could not read {file.name}: {e}")
        st.session_state.chunks = all_chunks
        st.session_state.history = []
        if all_chunks:
            st.success(f"Successfully processed {len(uploaded_files)} PDF(s) and extracted {len(all_chunks)} text sections!")
        else:
            st.warning("No readable text was found in the PDFs.")

st.divider()
st.subheader("💬 Ask Questions")
question = st.text_input("Enter your question", placeholder="Example: What is the policy cancellation procedure?")

if st.button("Get Answer"):
    if not st.session_state.chunks:
        st.warning("Please upload and process your PDFs first.")
    elif not question.strip():
        st.warning("Please enter a question.")
    else:
        matches = find_answer(question, st.session_state.chunks)
        if matches:
            st.session_state.history.append({"question": question, "matches": matches})
        else:
            st.warning("No relevant information was found in the uploaded documents.")

for item in reversed(st.session_state.history):
    st.markdown("### You asked:")
    st.write(item["question"])
    st.markdown("### Relevant information found:")
    for score, chunk in item["matches"]:
        with st.container(border=True):
            st.write(chunk["text"])
            st.caption(f"Source: {chunk['file']} | Page: {chunk['page']}")

st.divider()
st.caption("Prototype: Retrieves relevant passages from uploaded PDF documents using keyword matching and displays their source and page number. It does not generate AI-written answers.")
