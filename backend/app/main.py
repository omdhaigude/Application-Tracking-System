from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

from app.utils.file_parsers import extract_resume_text
from app.utils.text_processing import (
    preprocess_text,
    calculate_similarity_score,
    calculate_keyword_match_score,
    calculate_final_ats_score,
    classify_score,
    generate_suggestions,
)

# app initialize
app = FastAPI(title="ATS Resume Analyzer API")

#enable communication btw frontend and backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "ATS Resume Analyzer backend is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    file_bytes = await resume.read()

    try:
        resume_raw_text = extract_resume_text(resume.filename, file_bytes)
    except ValueError as error:
        return {"error": str(error)}
    except Exception:
        return {"error": "Failed to read resume file."}

    if not resume_raw_text.strip():
        return {"error": "No text could be extracted from the resume."}

    if not job_description.strip():
        return {"error": "Job description cannot be empty."}

    processed_resume = preprocess_text(resume_raw_text)
    processed_jd = preprocess_text(job_description)

    if not processed_resume:
        return {"error": "Resume content is empty after preprocessing."}

    if not processed_jd:
        return {"error": "Job description is empty after preprocessing."}

    similarity_score = calculate_similarity_score(processed_resume, processed_jd)
    keyword_score, matched_keywords, missing_keywords = calculate_keyword_match_score(
        resume_raw_text, job_description
    )
    final_score = calculate_final_ats_score(similarity_score, keyword_score)
    score_label = classify_score(final_score)

    suggestions = generate_suggestions(
        final_score=final_score,
        similarity_score=similarity_score,
        keyword_score=keyword_score,
        missing_keywords=missing_keywords,
    )

    return {
        "resume_filename": resume.filename,
        "ats_score": final_score,
        "score_label": score_label,
        "similarity_score": similarity_score,
        "keyword_score": keyword_score,
        "matched_keywords": matched_keywords[:20],
        "missing_keywords": missing_keywords[:20],
        "suggestions": suggestions,
    }