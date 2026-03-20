"""
extractor.py – Extract skills, job titles, and years of experience
from plain text using spaCy NLP + curated keyword lists.
"""
import re
import spacy

# Load spaCy model (medium English model for better NER)
try:
    nlp = spacy.load("en_core_web_md")
except OSError:
    from spacy.cli import download
    download("en_core_web_md")
    nlp = spacy.load("en_core_web_md")

# ── Skill taxonomy (expandable) ───────────────────────────────────────────────
TECH_SKILLS = {
    # Cloud & Infrastructure
    "aws", "gcp", "azure", "kubernetes", "docker", "terraform", "cloudformation",
    "ec2", "s3", "lambda", "rds", "dynamodb", "kafka", "spark", "airflow",
    # AI/ML
    "python", "machine learning", "deep learning", "nlp", "llm", "langchain",
    "pytorch", "tensorflow", "scikit-learn", "huggingface", "openai", "rag",
    "vector database", "chromadb", "faiss", "fine-tuning",
    # Program/Project Management
    "jira", "confluence", "roadmap", "okr", "agile", "scrum", "kanban",
    "risk management", "stakeholder management", "pmp", "pmi", "safe",
    # Databases & Data
    "sql", "nosql", "mongodb", "postgresql", "mysql", "bigquery", "snowflake",
    # Security & Reliability
    "soc2", "gdpr", "sre", "slo", "sla", "incident management", "postmortem",
    "ci/cd", "github actions", "jenkins", "devops",
}

TPM_TITLES = {
    "technical program manager", "senior technical program manager",
    "staff technical program manager", "principal technical program manager",
    "engineering program manager", "tpm", "senior tpm", "staff tpm",
    "program manager", "senior program manager", "director of engineering",
    "vp of engineering", "product manager", "senior product manager",
}


def extract_skills(text: str) -> set:
    text_lower = text.lower()
    found = set()
    for skill in TECH_SKILLS:
        # match whole word / phrase
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.add(skill)
    return found


def extract_titles(text: str) -> list:
    text_lower = text.lower()
    return [t for t in TPM_TITLES if t in text_lower]


def extract_years_experience(text: str) -> int:
    """
    Parse patterns like '7+ years', '5 years of experience', '10-year career'.
    Returns the highest number found (conservative estimate).
    """
    patterns = [
        r"(\d+)\+?\s*years?\s*of\s*(?:professional\s*)?experience",
        r"(\d+)\+?\s*years?\s*(?:in|of|working)",
        r"(\d+)\-year",
    ]
    years = []
    for p in patterns:
        for m in re.finditer(p, text.lower()):
            years.append(int(m.group(1)))
    return max(years) if years else 0


def extract_entities(text: str) -> dict:
    """Run full NLP extraction on a text block."""
    doc = nlp(text)
    orgs = list({ent.text for ent in doc.ents if ent.label_ == "ORG"})
    return {
        "skills":           sorted(extract_skills(text)),
        "titles":           extract_titles(text),
        "years_experience": extract_years_experience(text),
        "organizations":    orgs[:10],
    }
