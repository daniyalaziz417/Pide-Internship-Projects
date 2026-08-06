# Resume Analyzer

A full-stack resume analyzer: upload a resume (PDF/DOCX/TXT), optionally paste a job
description, and get an AI-generated report — overall score, ATS score, keyword match,
strengths, weaknesses, and specific improvement suggestions.

- **Backend:** FastAPI (Python)
- **Frontend:** Plain HTML / CSS / JavaScript (no build step needed)
- **LLM:** Free Groq API
- **Model:** llama-3.3-70b-versatile



## 1. Get a free Groq API key

1. Go to https://console.groq.com/keys
2. Sign up (free) and create an API key
3. Copy the key

## 2. Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate

pip install -r requirements.txt


uvicorn main:app --reload --port 8000


The API will run at **http://localhost:8000**. Check it's alive:
- http://localhost:8000/health

## 3. Frontend setup

No build tools needed. Just open the file directly in your browser:

frontend/index.html


## How it works

1. User uploads a resume file and (optionally) pastes a job description in the browser.
2. The frontend sends both to the FastAPI backend as `multipart/form-data` on `POST /analyze`.
3. The backend extracts plain text from the file (`extract.py` — supports PDF, DOCX, TXT).
4. The backend sends the resume text (and job description, if provided) to Groq's free
   LLM API with a structured prompt (`llm.py`), asking for a strict JSON response.
5. The JSON is returned to the frontend and rendered as score circles, lists, and
   keyword tags (`script.js`).

