"""
main.py
FastAPI backend for the Resume Analyzer.

Run with:
    uvicorn main:app --reload --port 8000
"""

import os
from dotenv import load_dotenv

load_dotenv()  # load GROQ_API_KEY etc. from backend/.env

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from extract import extract_text
from llm import analyze_resume

app = FastAPI(title="Resume Analyzer API", version="1.0.0")

# Allow the frontend (served from anywhere - file:// or a local dev server) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE_MB = 5


@app.get("/")
def root():
    return {"status": "ok", "message": "Resume Analyzer API is running."}


@app.get("/health")
def health():
    return {"status": "healthy", "groq_key_configured": bool(os.environ.get("GROQ_API_KEY"))}


@app.post("/analyze")
async def analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(default=""),
):
    # --- Validate file ---
    if not resume.filename.lower().endswith((".pdf", ".docx", ".txt")):
        raise HTTPException(status_code=400, detail="Please upload a PDF, DOCX, or TXT file.")

    file_bytes = await resume.read()
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(status_code=400, detail=f"File too large. Max size is {MAX_FILE_SIZE_MB}MB.")

    # --- Extract text ---
    try:
        resume_text = extract_text(resume.filename, file_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if len(resume_text.strip()) < 50:
        raise HTTPException(
            status_code=400,
            detail="Extracted text is too short to analyze. Please check the file content.",
        )

    # --- Run LLM analysis ---
    try:
        result = analyze_resume(resume_text, job_description)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    result["_meta"] = {
        "filename": resume.filename,
        "resume_char_count": len(resume_text),
        "job_description_provided": bool(job_description.strip()),
    }

    return result


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
