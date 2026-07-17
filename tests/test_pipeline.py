"""
test_pipeline.py
------------------
Basic unit tests for text_cleaner, skill_extractor, job_matcher, and
roadmap_generator. Run with:

    pytest tests/test_pipeline.py -v
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from text_cleaner import clean_text
from skill_extractor import extract_skills, load_skill_dictionary
from job_matcher import calculate_match_scores, load_job_roles
from roadmap_generator import generate_roadmap


def test_clean_text_preserves_special_symbols():
    raw = "Skilled in C++, C#, and .NET Framework."
    cleaned = clean_text(raw)
    assert "c++" in cleaned
    assert "c#" in cleaned
    assert ".net" in cleaned


def test_clean_text_lowercases_and_strips_bullets():
    raw = "• Python\n• SQL"
    cleaned = clean_text(raw)
    assert "python" in cleaned
    assert "sql" in cleaned
    assert "•" not in cleaned


def test_extract_skills_finds_known_skills():
    cleaned = clean_text("Experience with Python, Pandas, SQL, and Docker.")
    skill_df = load_skill_dictionary()
    result = extract_skills(cleaned, skill_df)
    assert "python" in result["found_skills"]
    assert "sql" in result["found_skills"]
    assert "docker" in result["found_skills"]


def test_extract_skills_ignores_substring_false_positives():
    # "r" should not match inside "docker" etc.
    cleaned = clean_text("Experience with Docker and Kubernetes.")
    skill_df = load_skill_dictionary()
    result = extract_skills(cleaned, skill_df)
    assert "r" not in result["found_skills"]


def test_calculate_match_scores_returns_valid_dataframe():
    job_roles_df = load_job_roles()
    skills = ["python", "sql", "pandas", "excel", "power bi"]
    scores_df = calculate_match_scores(skills, job_roles_df)

    assert not scores_df.empty
    assert "job_role" in scores_df.columns
    assert "match_score" in scores_df.columns
    assert scores_df["match_score"].between(0, 100).all()

    # Data Analyst should score highly given these skills
    top_role = scores_df.iloc[0]["job_role"]
    assert top_role == "Data Analyst"


def test_calculate_match_scores_empty_skills():
    job_roles_df = load_job_roles()
    scores_df = calculate_match_scores([], job_roles_df)
    assert not scores_df.empty
    assert (scores_df["match_score"] >= 0).all()


def test_generate_roadmap_with_missing_skills():
    missing = ["fastapi", "docker", "mlflow", "cloud deployment"]
    roadmap = generate_roadmap(missing, weeks=4)
    assert len(roadmap) == 4
    assert roadmap[0]["skill"] == "fastapi"


def test_generate_roadmap_no_missing_skills():
    roadmap = generate_roadmap([], weeks=4)
    assert roadmap[0]["skill"] is None
    assert "great match" in roadmap[0]["focus"].lower()


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
