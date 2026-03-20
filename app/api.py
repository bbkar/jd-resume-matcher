"""
api.py – FastAPI service: POST /match to score resume vs JD.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.scorer import score_resume
from app.loader import load_text

app = FastAPI(
    title="JD ↔ Resume Matcher",
    description="Score and rank resumes against a job description using NLP + semantic similarity.",
    version="1.0.0",
)


class MatchRequest(BaseModel):
    job_description: str   # raw text or file path
    resume:          str   # raw text or file path


class MatchResponse(BaseModel):
    composite_score:     float
    grade:               str
    semantic_similarity: float
    skill_match_score:   float
    title_match_score:   float
    matched_skills:      list[str]
    missing_skills:      list[str]
    bonus_skills:        list[str]
    jd_years_required:   int
    resume_years_found:  int
    experience_gap:      int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/match", response_model=MatchResponse)
def match(req: MatchRequest):
    if not req.job_description.strip() or not req.resume.strip():
        raise HTTPException(status_code=400, detail="Both job_description and resume are required.")
    jd_text     = load_text(req.job_description)
    resume_text = load_text(req.resume)
    result      = score_resume(jd_text, resume_text)
    return MatchResponse(**result)


@app.post("/batch-match")
def batch_match(job_description: str, resumes: list[str]):
    """Score multiple resumes against one JD and return ranked results."""
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="job_description is required.")
    jd_text = load_text(job_description)
    results = []
    for i, resume in enumerate(resumes):
        resume_text = load_text(resume)
        result      = score_resume(jd_text, resume_text)
        result["resume_index"] = i
        results.append(result)
    return sorted(results, key=lambda x: x["composite_score"], reverse=True)
