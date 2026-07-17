"""
app.py
-------
Streamlit dashboard for the AI Resume Analyzer and Job Recommendation System.

Run with:
    streamlit run app.py
"""

import io
import tempfile
import os
import pandas as pd
import plotly.express as px
import streamlit as st

from resume_parser import extract_resume_text, validate_file
from text_cleaner import clean_text
from skill_extractor import extract_skills, load_skill_dictionary
from job_matcher import calculate_match_scores, load_job_roles
from roadmap_generator import generate_roadmap, format_roadmap_text

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🧠",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
st.sidebar.title("🧠 AI Resume Analyzer")
st.sidebar.markdown(
    "Upload your resume, pick a target role, and get a match score, "
    "skill-gap analysis, and a learning roadmap."
)

job_roles_df = load_job_roles()
role_names = job_roles_df["job_role"].tolist()

target_role = st.sidebar.selectbox("🎯 Select target role", role_names)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Responsible AI note:** This tool gives guidance only. It does not "
    "score gender, age, religion, nationality, or disability, and match "
    "scores are estimates, not hiring decisions."
)

# ---------------------------------------------------------------------------
# Main - Upload
# ---------------------------------------------------------------------------
st.title("AI Resume Analyzer and Job Recommendation System")
st.write(
    "Upload a **PDF or DOCX** resume to see how well it matches your "
    "target role, which skills are missing, and a suggested learning path."
)

uploaded_file = st.file_uploader("📄 Upload your resume", type=["pdf", "docx"])

if uploaded_file is not None:
    file_bytes = uploaded_file.getvalue()
    is_valid, message = validate_file(uploaded_file.name, len(file_bytes))

    if not is_valid:
        st.error(message)
    else:
        st.success(f"Uploaded: **{uploaded_file.name}** ({len(file_bytes) / 1024:.1f} KB)")

        # Save to a temp file for extraction, then clean up
        suffix = os.path.splitext(uploaded_file.name)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        try:
            with st.spinner("Extracting resume text..."):
                raw_text = extract_resume_text(tmp_path, uploaded_file.name)
                cleaned = clean_text(raw_text)

            with st.spinner("Extracting skills..."):
                skill_df = load_skill_dictionary()
                skill_result = extract_skills(cleaned, skill_df)
                found_skills = skill_result["found_skills"]
                by_category = skill_result["by_category"]

            with st.spinner("Matching against job roles..."):
                match_df = calculate_match_scores(found_skills, job_roles_df)

            # -----------------------------------------------------------------
            # Layout: two columns
            # -----------------------------------------------------------------
            col1, col2 = st.columns([1, 1])

            with col1:
                st.subheader("🧩 Extracted Skills")
                if found_skills:
                    for category, skills in by_category.items():
                        st.markdown(f"**{category}:** {', '.join(s.title() for s in skills)}")
                else:
                    st.warning("No known skills were detected. Try a different resume or expand the skill dictionary.")

            with col2:
                st.subheader(f"🎯 Match Score — {target_role}")
                role_row = match_df[match_df["job_role"] == target_role].iloc[0]
                score = role_row["match_score"]

                st.metric(label="Match Score", value=f"{score}%")
                st.progress(min(int(score), 100))

                st.markdown("**✅ Skills Found for this role:**")
                st.write(", ".join(s.title() for s in role_row["matched_skills"]) or "None")

                st.markdown("**❌ Missing Skills for this role:**")
                st.write(", ".join(s.title() for s in role_row["missing_skills"]) or "None — great match!")

            st.markdown("---")

            # -----------------------------------------------------------------
            # Chart: match score across all roles
            # -----------------------------------------------------------------
            st.subheader("📊 Match Scores Across All Roles")
            chart_df = match_df.sort_values("match_score", ascending=True)
            fig = px.bar(
                chart_df,
                x="match_score",
                y="job_role",
                orientation="h",
                labels={"match_score": "Match Score (%)", "job_role": "Job Role"},
                text="match_score",
            )
            fig.update_traces(textposition="outside")
            st.plotly_chart(fig, use_container_width=True)

            # -----------------------------------------------------------------
            # Top recommendations
            # -----------------------------------------------------------------
            st.subheader("🏆 Top 3 Recommended Roles")
            top3 = match_df.head(3)
            for i, row in top3.iterrows():
                st.markdown(f"**{i + 1}. {row['job_role']} — {row['match_score']}%**")

            st.markdown("---")

            # -----------------------------------------------------------------
            # Learning roadmap for the selected target role
            # -----------------------------------------------------------------
            st.subheader(f"🗺️ Suggested Learning Roadmap — {target_role}")
            missing_for_target = role_row["missing_skills"]
            roadmap = generate_roadmap(missing_for_target)
            for item in roadmap:
                skill_label = item["skill"].title() if item["skill"] else "Review"
                st.markdown(f"**Week {item['week']}: {skill_label}** — {item['focus']}")

            # -----------------------------------------------------------------
            # Downloadable report
            # -----------------------------------------------------------------
            st.markdown("---")
            st.subheader("📥 Download Analysis Report")

            report_lines = [
                f"AI Resume Analyzer Report",
                f"Target Role: {target_role}",
                f"Match Score: {score}%",
                "",
                "Skills Found:",
                *[f"- {s.title()}" for s in found_skills],
                "",
                "Missing Skills (for target role):",
                *[f"- {s.title()}" for s in missing_for_target],
                "",
                "Recommended Roles:",
                *[f"{i+1}. {r['job_role']} - {r['match_score']}%" for i, r in top3.iterrows()],
                "",
                "Suggested Roadmap:",
                format_roadmap_text(roadmap),
            ]
            report_text = "\n".join(report_lines)

            st.download_button(
                label="Download Report (.txt)",
                data=report_text,
                file_name="resume_analysis_report.txt",
                mime="text/plain",
            )

        finally:
            # Clean up temp file — resumes are not stored permanently
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
else:
    st.info("👆 Upload a resume to get started.")
