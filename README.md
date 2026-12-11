# Policy & Contract Q&A Chatbot

A student project prototype built with Python and Streamlit. It lets users upload policy or contract PDFs, ask questions, and retrieve a relevant passage with its source filename and page number.

## Features

- Upload one or more text-based PDF files.
- Extract text page by page using PyPDF.
- Divide extracted text into overlapping sections (chunks).
- Rank sections using keyword overlap with the question.
- Display the best-matching passage with its source filename and page number.

## Technology choices

- **Python:** suitable for text processing and has libraries for PDF handling and web-app development.
- **Streamlit:** provides a simple interactive web interface without needing separate frontend code.
- **PyPDF:** extracts selectable text from PDF documents.
- **Regular expressions:** tokenize the question and document text into words.
- **Keyword-overlap retrieval:** a lightweight method that compares question terms with each chunk and selects the chunk with the highest overlap.

The current working `app.py` uses keyword matching. It does **not** use an LLM, embeddings, FAISS, or generate AI-written answers. `rag_engine.py` is retained as an earlier experimental semantic-retrieval/LLM implementation and is not used by the current app.

## How the current app works

1. The user uploads one or more PDF files.
2. PyPDF extracts text from each page.
3. The text is split into overlapping chunks of up to 60 words, with a 45-word step.
4. The question is tokenized and common stopwords are removed.
5. Each chunk receives a score equal to the number of distinct question terms it shares.
6. The chunk with the highest positive score is displayed with its filename and page number.

## Run locally (Windows)

Use Python 3.10 or newer. Open Command Prompt in the project folder:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal (usually http://localhost:8501).

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Sign in to Streamlit Community Cloud using GitHub.
3. Choose **Create app**, select this repository and the `main` branch.
4. Set the main file path to `app.py`.
5. Deploy. Streamlit installs the packages listed in `requirements.txt`.

## Suggested manual checks

- Upload a text-based PDF and ask a question whose answer appears in it.
- Upload two PDFs and ask a question that appears in only one.
- Ask an unrelated question and confirm that the app reports no matching information.
- Try an empty question and try processing without uploading a PDF.
- Try a scanned/image-only PDF and note that OCR is not supported.

## Limitations and safe use

- Keyword matching is not semantic understanding; different wording may fail to retrieve the right passage.
- A matching passage is not guaranteed to fully answer the question. Verify important information in the original document.
- Scanned/image-only PDFs are not supported because OCR is not included.
- This is an educational prototype, not a legal advice system. Do not rely on it for legal decisions.
- Do not commit private contracts, confidential documents, passwords, API keys, or personal information to a public repository.

## Project structure

```text
Policy-Contract-QA-Chatbot/
├── app.py
├── rag_engine.py
├── requirements.txt
├── README.md
├── .gitignore
├── sample_documents/
│   └── README.md
└── evaluation/
    └── test_questions_template.csv
```
