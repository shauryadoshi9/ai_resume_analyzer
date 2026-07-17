"""
skill_extractor.py
--------------------
Extracts technical skills from cleaned resume text using a controlled
skill dictionary (keyword matching). Groups skills into categories.
"""

import re
import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
SKILL_DICT_PATH = os.path.join(DATA_DIR, "skill_dictionary.csv")


def load_skill_dictionary(path: str = SKILL_DICT_PATH) -> pd.DataFrame:
    """Load the controlled skill dictionary (skill -> category)."""
    return pd.read_csv(path)


def extract_skills(cleaned_text: str, skill_df: pd.DataFrame = None) -> dict:
    """
    Search the cleaned resume text for known skills.

    Parameters
    ----------
    cleaned_text : str, output of text_cleaner.clean_text()
    skill_df : DataFrame with columns ['skill', 'category']

    Returns
    -------
    dict : {
        "found_skills": [list of skills found],
        "by_category": {category: [skills]}
    }
    """
    if skill_df is None:
        skill_df = load_skill_dictionary()

    found_skills = []

    for _, row in skill_df.iterrows():
        skill = str(row["skill"]).lower().strip()
        # Build a regex that handles special characters like c++, c#, .net
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, cleaned_text, flags=re.IGNORECASE):
            found_skills.append(skill)

    # Group by category
    by_category = {}
    for _, row in skill_df.iterrows():
        skill = str(row["skill"]).lower().strip()
        category = row["category"]
        if skill in found_skills:
            by_category.setdefault(category, []).append(skill)

    return {
        "found_skills": sorted(set(found_skills)),
        "by_category": by_category,
    }


if __name__ == "__main__":
    from text_cleaner import clean_text

    sample = """
    Skills: Python, Pandas, NumPy, Machine Learning, Scikit-learn, SQL, Docker
    """
    cleaned = clean_text(sample)
    result = extract_skills(cleaned)
    print("Found skills:", result["found_skills"])
    print("By category:", result["by_category"])
