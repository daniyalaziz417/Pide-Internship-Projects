# Pide Internship Projects

This repository contains two separate projects built during my internship work:

1. **PIDE Research Assistant** (`research_bot/`): a fully local RAG chatbot for querying PIDE research papers.
2. **Resume Analyzer** (`resume_analyzer/`): details coming soon.

## 1. PIDE Research Assistant

A local Retrieval-Augmented Generation (RAG) chatbot that answers questions about PIDE research papers. Runs entirely on your machine using Ollama for embeddings/LLM, ChromaDB as the vector store, FastAPI as the backend, and a simple HTML/JS widget as the frontend. No external API keys required.

### Files
- `scraper.py` — downloads PIDE research PDFs into a local `data/` folder
- `ingest.py` — splits PDFs into chunks and stores embeddings in `chroma_db/`
- `main.py` — FastAPI backend serving a `/chat` endpoint
- `index.html` — simple chat widget frontend

### Setup

**Prerequisites:** Python 3.10+, [Ollama](https://ollama.com/download)

```bash
# 1. Pull the required local models
ollama pull nomic-embed-text
ollama pull qwen2.5:7b

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install fastapi uvicorn pydantic requests beautifulsoup4 pypdf chromadb
pip install langchain langchain-community langchain-core langchain-text-splitters langchain-ollama
```

### Running it

```bash
# (optional) scrape more PDFs into data/
python scraper.py

# build/refresh the vector database from PDFs in data/
python ingest.py

# start the backend
uvicorn main:app --reload --port 8000
```

Then open `index.html` in your browser and start chatting.

### Notes
- Add more PDFs to `data/` any time, then re-run `ingest.py` to refresh the vector store.


## 2. Resume Analyzer
# Resume Analyzer

A lightweight, full-stack AI resume analyzer. Upload a resume (PDF, DOCX, or TXT), optionally paste a target job description, and instantly receive structured, actionable feedback.

## Key Features

- **Multi-Format Parsing:** Supports PDF, DOCX, and plain TXT file uploads.
- **Comprehensive Scoring:** Computes overall score, ATS compatibility score, and keyword match rate.
- **Actionable Insights:** Pinpoints specific strengths, weaknesses, and concrete areas for improvement.
- **Zero Build Step:** Lightweight vanilla HTML/CSS/JS frontend.

## Tech Stack

- **Backend:** Python / FastAPI
- **Frontend:** Vanilla HTML, CSS, JavaScript
- **LLM Engine:** Groq API (`llama-3.3-70b-versatile`)

### Prerequisites

Get a free API key from the [Groq Console](https://console.groq.com/keys).

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the FastAPI server
uvicorn main:app --reload --port 8000

# Open index.html in the frontend folder.



