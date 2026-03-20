# 📄 JD ↔ Resume Matcher

An NLP-powered tool that scores how well a resume matches a job description using
**semantic similarity** (sentence-transformers), **skill extraction** (spaCy), and
**title matching** — returning a ranked composite score with actionable skill gap analysis.

> *"How well does this resume match a Senior TPM role at Google?"*
> *"Which 3 skills am I missing for this Anthropic position?"*

Built to demonstrate applied NLP for HR tech and recruiter tooling.

---

## How It Works

```
Job Description + Resume
        │
        ▼
┌───────────────────────────────────────────────┐
│  spaCy NLP Extractor                           │
│  • Skills (150+ tech/PM keywords)              │
│  • Job titles (20+ TPM/PM variants)            │
│  • Years of experience (regex patterns)        │
└───────────────┬───────────────────────────────┘
                │
                ▼
┌───────────────────────────────────────────────┐
│  Sentence-Transformers (all-MiniLM-L6-v2)      │
│  • Embed full JD and resume text               │
│  • Compute cosine similarity                   │
└───────────────┬───────────────────────────────┘
                │
                ▼
┌───────────────────────────────────────────────┐
│  Weighted Composite Score (0–100)              │
│  • 50% Semantic similarity                     │
│  • 30% Skill overlap (Jaccard)                 │
│  • 20% Title match                             │
└───────────────┬───────────────────────────────┘
                │
                ▼
    Score + Grade + Skill Gap Report
```

---

## Sample Output

```
=======================================================
  JD ↔ Resume Match Report
=======================================================
  Overall Score  : 78.4/100  Good Match 🟡
  Semantic Match : 81.2%
  Skill Match    : 71.0%
  Title Match    : 100.0%
  Experience     : 9y found / 7y required
-------------------------------------------------------
  ✅ Matched Skills : aws, ci/cd, confluence, jira, kafka,
                      kubernetes, mongodb, nlp, python, soc2
  ❌ Missing Skills : terraform
  ➕ Bonus Skills   : langchain, rag, huggingface
=======================================================
```

---

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/bbkar/jd-resume-matcher.git
cd jd-resume-matcher
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

### 2. Run via CLI

```bash
python -m app.cli --jd sample_data/sample_jd.txt --resume sample_data/sample_resume.txt
```

For JSON output:
```bash
python -m app.cli --jd sample_data/sample_jd.txt --resume sample_data/sample_resume.txt --json
```

### 3. Run the Streamlit UI

```bash
streamlit run app/streamlit_app.py
```
Then open `http://localhost:8501` and paste any JD + resume.

### 4. Run the FastAPI server

```bash
uvicorn app.api:app --reload
```

**Example request:**
```bash
curl -X POST http://localhost:8000/match \
  -H "Content-Type: application/json" \
  -d '{
    "job_description": "Senior TPM with 7+ years, Python, AWS, Kafka, Kubernetes...",
    "resume": "Senior TPM with 9 years at AWS. Expert in Python, Kafka, CI/CD..."
  }'
```

**Response:**
```json
{
  "composite_score": 78.4,
  "grade": "Good Match 🟡",
  "semantic_similarity": 81.2,
  "skill_match_score": 71.0,
  "title_match_score": 100.0,
  "matched_skills": ["aws", "ci/cd", "kafka", "python"],
  "missing_skills": ["terraform"],
  "bonus_skills": ["langchain", "rag"],
  "jd_years_required": 7,
  "resume_years_found": 9,
  "experience_gap": 0
}
```

---

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/match` | POST | Score one resume vs one JD |
| `/batch-match` | POST | Rank multiple resumes vs one JD |

Interactive docs: `http://localhost:8000/docs`

---

## File Formats Supported

- **Plain text** (`.txt`) — recommended
- **PDF** (`.pdf`) — via pypdf
- **Word doc** (`.docx`) — via python-docx
- **Raw string** — pass text directly in API/CLI

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Extending the Skill Taxonomy

Edit `TECH_SKILLS` in `app/extractor.py` to add domain-specific skills:

```python
TECH_SKILLS = {
    ...,
    "your-skill-here",
    "another-skill",
}
```

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| NLP / Entity Extraction | spaCy `en_core_web_md` |
| Semantic Embeddings | `sentence-transformers` (all-MiniLM-L6-v2, local) |
| Scoring Logic | Custom Jaccard + cosine composite |
| API | FastAPI + Uvicorn |
| UI | Streamlit |
| CLI | argparse |
| CI | GitHub Actions |

---

## Key Results

- Scores a resume against a JD in **< 2 seconds** (local inference, no API calls)
- Detects 150+ tech and PM skills across cloud, AI/ML, security, and program management domains
- Handles 20+ TPM/PM title variants for accurate title matching
- `batch-match` endpoint ranks unlimited resumes against one JD in a single call

---

## Author

**Bharath Kar** · [github.com/bbkar](https://github.com/bbkar) · Built as a personal project exploring applied NLP for talent matching and career tooling.
