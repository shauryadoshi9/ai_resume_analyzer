"""
job_matcher.py
---------------
Compares extracted resume skills against job-role requirements using
TF-IDF + cosine similarity. Produces ranked role recommendations and
per-role match scores.
"""

import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
JOB_ROLES_PATH = os.path.join(DATA_DIR, "job_roles.csv")


def load_job_roles(path: str = JOB_ROLES_PATH) -> pd.DataFrame:
    """Load job roles dataset. Each row: job_role, required_skills (comma-separated)."""
    df = pd.read_csv(path)
    df["required_skills"] = df["required_skills"].apply(
        lambda s: [skill.strip().lower() for skill in str(s).split(",")]
    )
    return df


def _skills_to_doc(skills: list[str]) -> str:
    """Turn a list of skills into a space-joined 'document' string for TF-IDF."""
    return " ".join(skill.replace(" ", "_") for skill in skills)


def calculate_match_scores(found_skills: list[str], job_roles_df: pd.DataFrame = None) -> pd.DataFrame:
    """
    Calculate a resume-to-role match score for every job role using
    TF-IDF vectors + cosine similarity over skill sets.

    Returns
    -------
    DataFrame with columns: job_role, match_score (0-100), matched_skills, missing_skills
    """
    if job_roles_df is None:
        job_roles_df = load_job_roles()

    resume_doc = _skills_to_doc(found_skills)
    role_docs = [_skills_to_doc(skills) for skills in job_roles_df["required_skills"]]

    corpus = [resume_doc] + role_docs
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus)

    resume_vector = tfidf_matrix[0]
    role_vectors = tfidf_matrix[1:]

    similarities = cosine_similarity(resume_vector, role_vectors).flatten()

    results = []
    for idx, row in job_roles_df.reset_index(drop=True).iterrows():
        required = set(row["required_skills"])
        found_set = set(found_skills)
        matched = sorted(required & found_set)
        missing = sorted(required - found_set)

        # Blend TF-IDF cosine similarity with simple overlap ratio for
        # a more intuitive, stable score (avoids 0% when overlap exists
        # but TF-IDF geometry is skewed by rare terms).
        overlap_ratio = len(matched) / len(required) if required else 0
        blended_score = 0.5 * similarities[idx] + 0.5 * overlap_ratio

        results.append({
            "job_role": row["job_role"],
            "match_score": round(blended_score * 100, 1),
            "matched_skills": matched,
            "missing_skills": missing,
        })

    results_df = pd.DataFrame(results).sort_values("match_score", ascending=False).reset_index(drop=True)
    return results_df


def recommend_top_roles(found_skills: list[str], top_n: int = 3, job_roles_df: pd.DataFrame = None) -> pd.DataFrame:
    """Return the top N recommended roles by match score."""
    scores_df = calculate_match_scores(found_skills, job_roles_df)
    return scores_df.head(top_n)


if __name__ == "__main__":
    sample_skills = ["python", "pandas", "machine learning", "scikit-learn", "sql"]
    df = calculate_match_scores(sample_skills)
    print(df.to_string(index=False))
