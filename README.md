# Policy & Contract Q&A Chatbot

A Streamlit application for uploading policy/contract PDFs, retrieving relevant passages, and optionally generating grounded answers with an LLM.

## Features
- Upload multiple text-based PDFs (20 MB maximum per file).
- Extract text page by page and retain filename/page citations.
- Split text into overlapping chunks and rank passages using keyword overlap.
- Optional AI-generated answers using the OpenAI API.
- Works without an API key in evidence-retrieval mode.
- Handles invalid, encrypted, oversized and scanned/image-only PDFs with user-facing messages.

## Technology and engineering decisions
- **Python:** practical for document processing, text retrieval and API integration.
- **Streamlit:** provides a fast interactive interface with minimal frontend boilerplate.
- **PyPDF:** extracts selectable text and page boundaries from PDFs.
- **Regular expressions and sets:** normalize words and efficiently calculate distinct keyword overlap.
- **Chunking with overlap:** keeps passages small enough to retrieve while reducing loss of context at chunk boundaries.
- **Optional OpenAI API:** produces natural-language answers from retrieved excerpts. It is optional so the application remains usable without an API key.

## Retrieval logic
1. Extract text separately from each PDF page.
2. Split each page into 100-word chunks with 20-word overlap.
3. Normalize the question and chunks into lowercase word tokens, removing common stopwords.
4. Score each chunk by the number of distinct query terms it shares.
5. Return up to three highest-scoring chunks.
6. If an API key is configured, send only those retrieved excerpts to the model. The system prompt instructs it to treat document content as untrusted reference data, answer only from excerpts, and not invent facts. Otherwise, display the retrieved evidence directly.

Keyword matching is lexical rather than semantic. Questions phrased very differently from the source text may not retrieve the best passage.

## Run locally (Windows)
Python 3.10 or newer is recommended.

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in the terminal (usually http://localhost:8501).

## Optional AI answers
To enable AI-generated answers, set an OpenAI API key as an environment variable. Never commit the real key.

Command Prompt (current terminal session):
```bat
set OPENAI_API_KEY=your_key_here
set OPENAI_MODEL=gpt-4o-mini
python -m streamlit run app.py
```

PowerShell:
```powershell
$env:OPENAI_API_KEY="your_key_here"
$env:OPENAI_MODEL="gpt-4o-mini"
python -m streamlit run app.py
```

For Streamlit Community Cloud, add `OPENAI_API_KEY` and optionally `OPENAI_MODEL` in the app's **Settings → Secrets**. Do not put secrets in source code or GitHub.

Without the key, the app still retrieves and displays evidence but does not generate AI-written answers. API usage may incur charges according to the provider's pricing.

## Deploy on Streamlit Community Cloud
1. Push this repository to GitHub.
2. Sign in to Streamlit Community Cloud using GitHub.
3. Create an app and select this repository and the `main` branch.
4. Set the main file path to `app.py`.
5. Deploy. Dependencies are installed from `requirements.txt`.
6. Add API credentials through Streamlit **Settings → Secrets** only if enabling AI answers.

## Run automated tests
```bash
python -m unittest discover -s tests -v
```

## Security and safe use
- API keys are read from Streamlit secrets or environment variables; no key is stored in the repository.
- `.gitignore` excludes virtual environments, local environment files and Streamlit secrets.
- PDF uploads are limited to 20 MB each; password-protected PDFs are skipped.
- Uploaded document text is treated as untrusted context in the optional LLM prompt.
- This is an educational prototype, not a legal advice system. Verify important information in the original document and do not upload confidential material to a public demo.

## Limitations
- OCR for scanned PDFs is not included.
- Keyword retrieval may miss semantically related passages with different wording.
- LLM answers depend on retrieved evidence and can still be wrong; verify citations and facts.
- AI answers require a valid API key and may incur usage charges.

## Project structure
```text
Policy-Contract-QA-Chatbot/
├── app.py
├── retrieval.py
├── requirements.txt
├── README.md
├── DESIGN_DECISIONS.md
├── .gitignore
├── .env.example
├── tests/
│   └── test_retrieval.py
├── sample_documents/
│   └── README.md
└── evaluation/
    └── test_questions_template.csv
```
