"""
scorer.py – Score a resume against a job description using:
  1. Semantic similarity (sentence-transformers cosine similarity)
  2. Skill overlap (Jaccard similarity on extracted skill sets)
  3. Title match bonus
Returns a weighted composite score (0–100) + detailed breakdown.
"""
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer, util
from app.extractor import extract_skills, extract_titles, extract_years_experience

load_dotenv()

EMBED_MODEL     = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
SEMANTIC_WEIGHT = float(os.getenv("SEMANTIC_WEIGHT", 0.5))
SKILL_WEIGHT    = float(os.getenv("SKILL_WEIGHT", 0.3))
TITLE_WEIGHT    = float(os.getenv("TITLE_WEIGHT", 0.2))

_model = None


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBED_MODEL)
    return _model


def semantic_score(jd_text: str, resume_text: str) -> float:
    model = get_model()
    emb_jd     = model.encode(jd_text,     convert_to_tensor=True)
    emb_resume = model.encode(resume_text, convert_to_tensor=True)
    return float(util.cos_sim(emb_jd, emb_resume))


def skill_score(jd_text: str, resume_text: str) -> dict:
    jd_skills     = extract_skills(jd_text)
    resume_skills = extract_skills(resume_text)
    matched       = jd_skills & resume_skills
    missing       = jd_skills - resume_skills
    extra         = resume_skills - jd_skills

    jaccard = len(matched) / len(jd_skills | resume_skills) if (jd_skills | resume_skills) else 0.0
    return {
        "score":          jaccard,
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "bonus_skills":   sorted(extra),
    }


def title_score(jd_text: str, resume_text: str) -> float:
    jd_titles     = set(extract_titles(jd_text))
    resume_titles = set(extract_titles(resume_text))
    if not jd_titles:
        return 1.0  # no title constraint in JD → full marks
    overlap = jd_titles & resume_titles
    return len(overlap) / len(jd_titles)


def score_resume(jd_text: str, resume_text: str) -> dict:
    sem   = semantic_score(jd_text, resume_text)
    skill = skill_score(jd_text, resume_text)
    title = title_score(jd_text, resume_text)

    composite = (
        SEMANTIC_WEIGHT * sem +
        SKILL_WEIGHT    * skill["score"] +
        TITLE_WEIGHT    * title
    ) * 100

    jd_yoe     = extract_years_experience(jd_text)
    resume_yoe = extract_years_experience(resume_text)

    return {
        "composite_score":      round(composite, 1),
        "grade":                _grade(composite),
        "semantic_similarity":  round(sem * 100, 1),
        "skill_match_score":    round(skill["score"] * 100, 1),
        "title_match_score":    round(title * 100, 1),
        "matched_skills":       skill["matched_skills"],
        "missing_skills":       skill["missing_skills"],
        "bonus_skills":         skill["bonus_skills"],
        "jd_years_required":    jd_yoe,
        "resume_years_found":   resume_yoe,
        "experience_gap":       max(0, jd_yoe - resume_yoe),
    }


def _grade(score: float) -> str:
    if score >= 80:  return "Strong Match ✅"
    if score >= 60:  return "Good Match 🟡"
    if score >= 40:  return "Partial Match 🟠"
    return "Weak Match 🔴"
