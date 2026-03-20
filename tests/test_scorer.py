"""
Tests for scorer and extractor modules.
"""
import pytest
from app.extractor import extract_skills, extract_titles, extract_years_experience
from app.scorer import skill_score, title_score


def test_extract_skills_basic():
    text = "We need expertise in Python, AWS, Kafka, and Kubernetes."
    skills = extract_skills(text)
    assert "python" in skills
    assert "aws" in skills
    assert "kafka" in skills
    assert "kubernetes" in skills


def test_extract_titles():
    text = "We are hiring a Senior Technical Program Manager with 8+ years of experience."
    titles = extract_titles(text)
    assert "senior technical program manager" in titles


def test_extract_years():
    assert extract_years_experience("10+ years of experience required") == 10
    assert extract_years_experience("5 years working in cloud") == 5
    assert extract_years_experience("No experience mentioned") == 0


def test_skill_score_perfect_match():
    jd = "Required: Python, AWS, Kafka"
    resume = "Experienced with Python, AWS, and Kafka pipelines"
    result = skill_score(jd, resume)
    assert result["score"] > 0.5
    assert "python" in result["matched_skills"]
    assert len(result["missing_skills"]) == 0


def test_skill_score_no_match():
    jd = "Requires React, TypeScript, GraphQL"
    resume = "Expert in Python, AWS, Kafka"
    result = skill_score(jd, resume)
    assert result["score"] == 0.0
    assert len(result["matched_skills"]) == 0


def test_title_score_match():
    jd     = "We are hiring a Technical Program Manager"
    resume = "Technical Program Manager at AWS"
    assert title_score(jd, resume) == 1.0


def test_title_score_no_match():
    jd     = "We are hiring a Senior Software Engineer"
    resume = "Technical Program Manager at AWS"
    assert title_score(jd, resume) == 1.0  # no TPM titles in JD → full marks
