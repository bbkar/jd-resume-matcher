"""
API endpoint tests using FastAPI TestClient with mocked scorer.
"""
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.api import app

client = TestClient(app)

MOCK_RESULT = {
    "composite_score": 72.5, "grade": "Good Match 🟡",
    "semantic_similarity": 75.0, "skill_match_score": 68.0, "title_match_score": 100.0,
    "matched_skills": ["python", "aws", "kafka"],
    "missing_skills": ["terraform"],
    "bonus_skills": ["mongodb"],
    "jd_years_required": 7, "resume_years_found": 9, "experience_gap": 0,
}


def test_health():
    assert client.get("/health").status_code == 200


def test_match_empty_inputs():
    resp = client.post("/match", json={"job_description": "", "resume": "Some resume"})
    assert resp.status_code == 400


@patch("app.api.score_resume", return_value=MOCK_RESULT)
def test_match_success(mock_score):
    resp = client.post("/match", json={
        "job_description": "We need a TPM with Python and AWS skills, 7+ years experience.",
        "resume":          "Senior TPM with 9 years. Expert in Python, AWS, Kafka, MongoDB.",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["composite_score"] == 72.5
    assert "python" in data["matched_skills"]
    assert "terraform" in data["missing_skills"]
