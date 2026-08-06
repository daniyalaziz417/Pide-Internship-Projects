# PIDE Research Assistant

A fully local RAG chatbot that answers questions about PIDE research papers using Ollama (local LLM + embeddings), ChromaDB (vector store), FastAPI (backend), and a simple HTML/JS chat widget (frontend). No external API keys needed.

**Project files:**
- `scraper.py` — downloads PIDE research PDFs into `data/`
- `ingest.py` — chunks the PDFs and stores embeddings in `chroma_db/`
- `main.py` — FastAPI backend that answers questions using the vector store + local LLM
- `index.html` — chat widget frontend

---

## 1. Prerequisites

- Python 3.10+ installed
- [Ollama](https://ollama.com/download) installed on your machine (Windows/Mac/Linux)

## 2. Install and start Ollama

1. Install Ollama from https://ollama.com/download
2. Pull the two models this project needs (embeddings + chat model):

```bash
ollama pull nomic-embed-text
ollama pull qwen2.5:7b
```

3. Make sure the Ollama app/service is running in the background (on most systems it starts automatically after install, or run `ollama serve`).

## 3. Set up the project folder

Put these files in one project folder:

```
pide-bot/
├── scraper.py
├── ingest.py
├── main.py
├── index.html
└── data/        (create this folder — PDFs go here)
```

Create the `data` folder if it doesn't exist:

```bash
mkdir data
```

## 4. Create a virtual environment (recommended)

```bash
python -m venv venv
```

Activate it:
- Windows: `venv\Scripts\activate`
- Mac/Linux: `source venv/bin/activate`

## 5. Install Python dependencies

```bash
pip install fastapi uvicorn pydantic requests beautifulsoup4 pypdf chromadb
pip install langchain langchain-community langchain-core langchain-text-splitters langchain-ollama
```

## 6. (Optional) Scrape more PDFs from PIDE

If you want to auto-download more research papers instead of adding them manually:

```bash
python scraper.py
```

This saves PDFs into `./data`. It skips files already downloaded. Edit `max_papers=5` at the bottom of `scraper.py` if you want more/fewer papers per run.

## 7. Ingest the PDFs (build the vector database)

Run this every time you add new PDFs to `data/`:

```bash
python ingest.py
```

This reads all PDFs in `data/`, splits them into chunks, generates embeddings locally via Ollama, and saves them into `./chroma_db`. You should see:

```
Success! Processed <N> chunks from PIDE documents.
```

## 8. Start the backend server

```bash
uvicorn main:app --reload --port 8000
```

Keep this terminal running. It hosts the `/chat` endpoint at `http://localhost:8000/chat`.

## 9. Open the chat widget

Just open `index.html` directly in your browser (double-click it, or right-click → Open With → Browser).

Type a question in the box and hit **Send** — it will call your local FastAPI backend, which retrieves relevant chunks from ChromaDB and asks the local `qwen2.5:7b` model to answer.

---

## Typical workflow after first-time setup

Whenever you add new PDFs later:

```bash
# 1. (optional) get more papers
python scraper.py

# 2. re-ingest everything in data/
python ingest.py

# 3. start the backend
uvicorn main:app --reload --port 8000

# 4. open index.html in your browser
```

