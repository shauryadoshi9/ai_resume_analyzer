"""
roadmap_generator.py
-----------------------
Generates a simple, rule-based weekly learning roadmap based on
missing skills for a selected target role.
"""

# Basic learning-topic hints per skill (extendable)
LEARNING_HINTS = {
    "fastapi": "Learn FastAPI basics: routing, request/response models, docs (Swagger UI).",
    "docker": "Learn Docker fundamentals: images, containers, Dockerfile, docker-compose.",
    "mlflow": "Learn MLflow for experiment tracking and model registry.",
    "cloud deployment": "Learn to deploy models on AWS/GCP/Azure or Streamlit Cloud.",
    "kubernetes": "Learn Kubernetes basics: pods, deployments, services.",
    "aws": "Learn core AWS services: S3, EC2, Lambda, IAM.",
    "sql": "Practice SQL: joins, aggregations, window functions.",
    "power bi": "Learn Power BI: data modeling, DAX, dashboards.",
    "tensorflow": "Build and train a simple TensorFlow model.",
    "pytorch": "Build and train a simple PyTorch model.",
    "nlp": "Learn NLP basics: tokenization, embeddings, text classification.",
    "transformers": "Learn Hugging Face Transformers: pipelines, fine-tuning.",
    "opencv": "Learn OpenCV: image loading, filtering, contour detection.",
    "yolo": "Learn YOLO object detection basics and training a custom model.",
    "git": "Practice Git: branching, commits, pull requests.",
    "rest api": "Learn to build and consume REST APIs.",
    "spark": "Learn Apache Spark for distributed data processing.",
    "airflow": "Learn Apache Airflow for workflow orchestration (DAGs).",
}

DEFAULT_HINT = "Study the fundamentals and build one small project using this skill."


def generate_roadmap(missing_skills: list[str], weeks: int = 4) -> list[dict]:
    """
    Generate a simple week-by-week roadmap covering the given missing skills.

    Parameters
    ----------
    missing_skills : list[str]
    weeks : int, number of weeks to spread skills across

    Returns
    -------
    list of dicts: [{"week": 1, "skill": "fastapi", "focus": "..."}]
    """
    if not missing_skills:
        return [{"week": 1, "skill": None, "focus": "No missing skills detected. Great match!"}]

    roadmap = []
    skills_to_cover = missing_skills[:weeks] if len(missing_skills) >= weeks else missing_skills

    # If fewer skills than weeks, repeat/expand with deeper practice weeks
    for i in range(weeks):
        if i < len(skills_to_cover):
            skill = skills_to_cover[i]
            focus = LEARNING_HINTS.get(skill, DEFAULT_HINT)
        else:
            skill = skills_to_cover[-1] if skills_to_cover else None
            focus = "Build a small end-to-end project combining the skills learned so far."

        roadmap.append({
            "week": i + 1,
            "skill": skill,
            "focus": focus,
        })

    return roadmap


def format_roadmap_text(roadmap: list[dict]) -> str:
    """Format roadmap list as readable text (used in reports)."""
    lines = []
    for item in roadmap:
        skill_label = item["skill"].title() if item["skill"] else "Review"
        lines.append(f"Week {item['week']}: {skill_label} — {item['focus']}")
    return "\n".join(lines)


if __name__ == "__main__":
    missing = ["fastapi", "docker", "mlflow", "cloud deployment"]
    roadmap = generate_roadmap(missing)
    print(format_roadmap_text(roadmap))
