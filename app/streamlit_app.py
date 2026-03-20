"""
streamlit_app.py – Interactive web UI for the JD ↔ Resume Matcher.
Run: streamlit run app/streamlit_app.py
"""
import streamlit as st
from app.scorer import score_resume

st.set_page_config(page_title="JD ↔ Resume Matcher", page_icon="📄", layout="wide")

st.title("📄 JD ↔ Resume Matcher")
st.caption("Powered by sentence-transformers + spaCy NLP · Runs fully locally · No data sent to any server")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Job Description")
    jd_text = st.text_area("Paste the full job description here", height=400, key="jd")

with col2:
    st.subheader("Resume")
    resume_text = st.text_area("Paste the full resume text here", height=400, key="resume")

if st.button("🔍 Analyze Match", use_container_width=True):
    if not jd_text.strip() or not resume_text.strip():
        st.error("Please paste both a job description and a resume.")
    else:
        with st.spinner("Analyzing..."):
            result = score_resume(jd_text, resume_text)

        # ── Score overview ────────────────────────────────────────────────────
        st.divider()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Overall Score",      f"{result['composite_score']}/100")
        c2.metric("Semantic Similarity", f"{result['semantic_similarity']}%")
        c3.metric("Skill Match",         f"{result['skill_match_score']}%")
        c4.metric("Title Match",         f"{result['title_match_score']}%")

        st.subheader(result["grade"])

        # ── Experience ───────────────────────────────────────────────────────
        exp_col1, exp_col2 = st.columns(2)
        exp_col1.info(f"📅 Resume shows **{result['resume_years_found']} years** of experience")
        if result["experience_gap"] > 0:
            exp_col2.warning(f"⚠️ JD requires **{result['jd_years_required']} years** — gap of {result['experience_gap']}y")
        else:
            exp_col2.success(f"✅ JD requires **{result['jd_years_required']} years** — requirement met")

        # ── Skills ────────────────────────────────────────────────────────────
        st.divider()
        sk1, sk2, sk3 = st.columns(3)
        with sk1:
            st.markdown("**✅ Matched Skills**")
            for s in result["matched_skills"]:
                st.markdown(f"- `{s}`")
        with sk2:
            st.markdown("**❌ Missing Skills**")
            for s in result["missing_skills"]:
                st.markdown(f"- `{s}`")
        with sk3:
            st.markdown("**➕ Bonus Skills** *(not in JD)*")
            for s in result["bonus_skills"]:
                st.markdown(f"- `{s}`")
