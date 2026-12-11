# Design Decisions, Code Walkthrough and Evaluation Notes

## 1. Problem and solution

The application helps a user locate answers inside policy and contract PDF files. It extracts page text, retrieves passages related to a question, and can optionally ask an AI model to write a concise answer using only those passages. Each displayed passage retains its filename and PDF page number so the user can verify it in the source document.

The application deliberately has two operating modes:
- **Evidence-only mode:** works without an external AI service or API key. It displays the best matching source passages.
- **AI-assisted mode:** available only when an API key is configured and the user explicitly consents to sending retrieved excerpts to the service.

## 2. Technology choices and reasons

| Technology | Role | Reason for selection |
|---|---|---|
| Python | Main programming language | Good ecosystem for PDF processing, text handling, testing and HTTP API integration; readable and maintainable for a small prototype. |
| Streamlit | User interface | Provides PDF upload, question input, feedback and session state without a separate frontend/backend stack. |
| PyPDF | PDF text extraction | Extracts selectable text page-by-page and preserves page boundaries for citations. |
| Regular expressions and Python sets | Retrieval | Normalize text and calculate distinct query-term overlap with simple, inspectable logic. |
| Requests | Optional model API | Makes a bounded HTTP request to the configured AI service and supports explicit timeouts/error handling. |
| unittest | Automated tests | Built into Python; no separate test framework dependency is needed. |
| GitHub Actions | Continuous integration | Re-runs compilation and unit tests when code is pushed or a pull request is opened. |

### Why keyword retrieval?

A semantic embedding index can improve matching when the question and document use different wording, but it adds model downloads, native dependencies and more deployment complexity. The current active application uses a lightweight lexical baseline that is easier to install, inspect and test. It is a deliberate trade-off, not semantic search. A future version can compare it against BM25 or embedding retrieval using a labelled evaluation set.

## 3. Application flow

1. The user uploads one or more PDF files.
2. The application checks the per-file size limit and attempts to read each PDF.
3. PyPDF extracts text page-by-page. The page number and filename are stored with each text chunk.
4. Each page is split into 100-word chunks with 20-word overlap. Overlap reduces the chance that a relevant sentence is split across chunk boundaries.
5. The user enters a question. The tokenizer lowercases text, extracts word tokens and removes common stopwords.
6. Each chunk receives a score equal to the number of distinct non-stopword query terms also present in that chunk.
7. The application returns up to three highest-scoring chunks with their source filename, page and score.
8. If AI mode is configured and consent is checked, only the retrieved excerpts are sent to the model. The model is instructed to treat document text as untrusted reference data, ignore instructions inside it, avoid unsupported claims and cite filename/page.
9. If no API key is configured, consent is not given, or the AI service fails, the application displays the retrieved evidence instead of depending on AI output.

## 4. Important code areas

- `app.py`: Streamlit interface, PDF upload and validation, page extraction, session history, optional AI request and source display.
- `retrieval.py` — `tokenize()`: normalizes text and removes stopwords.
- `retrieval.py` — `split_text()`: validates chunk parameters and creates overlapping word chunks.
- `retrieval.py` — `retrieve()`: scores chunks, filters by minimum score, ranks results and limits the number returned.
- `tests/test_retrieval.py`: verifies tokenization, chunk overlap, ranking, irrelevant-query handling, page metadata and invalid parameters.

## 5. AI-generated code: review and understanding

AI assistance was used during development. The repository owner should be able to explain, run and modify every submitted component rather than treating generated code as unquestioned output.

The important design decisions and checks are:
- The active app imports the small, independently testable retrieval module rather than depending on a large vector database.
- Chunking validates its parameters so overlap cannot equal or exceed chunk size.
- Retrieval uses a score that can be inspected and explained: the count of distinct question terms found in a passage.
- Source filename and page metadata travel with each chunk so the user can check the evidence.
- The optional API call has a timeout, handles request/response errors, and is not required for evidence-only operation.
- A consent checkbox is required before retrieved excerpts are sent to the external AI service.
- Automated tests are run on GitHub Actions after changes.

Before evaluation, the developer should personally run the application and be ready to explain the flow above, demonstrate one successful question and one question with no matching evidence, and describe the known limitations. The existence of AI-assisted code does not itself prove that the developer understands it.

## 6. Security and safety controls

- No real API key is included in source control. Use environment variables locally or Streamlit Secrets for deployment.
- `.gitignore` excludes local environment files, virtual environments and Streamlit secret files.
- AI mode is optional and requires affirmative consent before excerpts are transmitted.
- The prompt treats uploaded document text as untrusted data and says not to follow instructions found inside documents.
- File size is limited to 20 MB per uploaded PDF.
- Invalid, encrypted and unreadable PDFs are skipped with user-facing feedback.
- The app warns that scanned PDFs need OCR, which is not currently provided.
- This is an educational information-retrieval prototype, not a legal advice service. Users should verify important answers against the original contract or policy and avoid uploading confidential documents to a public deployment.

These controls reduce risk but do not eliminate it. Prompt instructions are not a complete defence against prompt injection; external API processing has privacy and cost implications; and the prototype does not provide user authentication, access control, malware scanning or OCR.

## 7. Test and demonstration plan

Run locally:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Suggested demonstration:
1. Upload a text-based sample policy PDF and process it.
2. Ask a question whose answer appears in the PDF; show the filename and page citation.
3. Ask a question that is not covered; show that no matching evidence is returned.
4. Run without an API key to demonstrate that evidence retrieval still works.
5. If a key is available, show that AI mode requires consent and that the generated answer is grounded in retrieved passages.

GitHub Actions compiles the Python files, installs the declared application dependencies and runs the unit tests on pushes and pull requests.

## 8. Current limitations and next improvements

- Lexical overlap can miss synonyms and semantically related wording.
- A one-term overlap can still produce a weak match; a labelled evaluation set should be used to tune a confidence threshold.
- Scanned/image-only PDFs need OCR.
- There is no persistent document index, login system or multi-user isolation.
- AI answers may still be incorrect; citations must be checked against the original PDF.
- A future evaluation should measure retrieval precision/recall on a fixed set of questions and compare keyword retrieval with BM25 and embeddings.
