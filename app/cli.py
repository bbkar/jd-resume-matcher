"""
cli.py – Command-line interface: python -m app.cli --jd <file> --resume <file>
"""
import argparse
import json
from app.scorer import score_resume
from app.loader import load_text


def main():
    parser = argparse.ArgumentParser(description="Score a resume against a job description.")
    parser.add_argument("--jd",     required=True, help="Path to JD file or raw JD text")
    parser.add_argument("--resume", required=True, help="Path to resume file or raw resume text")
    parser.add_argument("--json",   action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    jd_text     = load_text(args.jd)
    resume_text = load_text(args.resume)
    result      = score_resume(jd_text, resume_text)

    if args.json:
        print(json.dumps(result, indent=2))
        return

    print("\n" + "="*55)
    print(f"  JD ↔ Resume Match Report")
    print("="*55)
    print(f"  Overall Score  : {result['composite_score']}/100  {result['grade']}")
    print(f"  Semantic Match : {result['semantic_similarity']}%")
    print(f"  Skill Match    : {result['skill_match_score']}%")
    print(f"  Title Match    : {result['title_match_score']}%")
    print(f"  Experience     : {result['resume_years_found']}y found / {result['jd_years_required']}y required")
    print("-"*55)
    print(f"  ✅ Matched Skills  : {', '.join(result['matched_skills']) or 'None'}")
    print(f"  ❌ Missing Skills  : {', '.join(result['missing_skills']) or 'None'}")
    print(f"  ➕ Bonus Skills    : {', '.join(result['bonus_skills']) or 'None'}")
    print("="*55 + "\n")


if __name__ == "__main__":
    main()
