# Policy & Contract Q&A Chatbot

A Streamlit prototype that lets users upload policy or contract PDFs, ask questions, and find relevant passages with page-level source information.

## Features

- Upload one or more text-based PDF files.
- Extract text page by page while preserving page numbers.
- Split extracted text into overlapping sections.
- Find a relevant section using simple keyword matching.
- Display the matched passage, PDF filename, and page number.

## How it works

1. **Upload:** Select one or more PDF documents.
2. **Extract:** The app reads selectable text from each PDF page.
3. **Chunk:** Page text is divided into small overlapping sections.
4. **Search:** The question is compared with each section using keyword overlap.
5. **Display:** The best-matching section is shown with its source filename and page.

## Requirements

- Python 3.10 or newer

## Run on Windows

Open a terminal in the project folder and run:

```bash
python -m venv .venv
```

Activate the environment in Command Prompt:

```bat
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the app:

```bash
python -m streamlit run app.py
```

Open the local URL shown in the terminal, usually http://localhost:8501.

## How to use

1. Upload one or more PDFs.
2. Click **Process Documents**.
3. Enter a question about the uploaded documents.
4. Click **Get Answer**.
5. Check the displayed passage and its source page.

## Limitations

- This version uses keyword matching; it does **not** generate AI-written answers.
- It is not a full semantic-search or RAG implementation.
- Scanned/image-only PDFs are not supported because OCR is not included.
- A relevant keyword match is not proof that the passage fully answers the question. Always verify the original PDF.
- This is a student project prototype, not a legal advice system.

## Project structure

```text
Policy-Contract-QA-Chatbot/
├── app.py
├── rag_engine.py
├── requirements.txt
├── README.md
├── sample_documents/
│   └── README.md
└── evaluation/
    └── test_questions_template.csv
```

`rag_engine.py` is retained as the earlier experimental embedding/FAISS/Ollama implementation. The current `app.py` prototype does not import or require it.
