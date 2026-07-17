# AI Resume Analyzer and Job Recommendation System

An NLP-based application that analyzes a resume (PDF or DOCX), compares it against
a set of job roles, calculates a match score, identifies missing skills, and
generates a simple learning roadmap — all through an interactive Streamlit dashboard.

---

## Features

- Upload a **PDF or DOCX** resume
- Extract and clean resume text (preserves technical symbols like `C++`, `C#`, `.NET`)
- Identify **20+ technical skills** using a controlled skill dictionary
- Compare the resume against **10 job roles** using TF-IDF + cosine similarity
- View a **match score** for any target role
- See **matched vs. missing skills**
- Get the **top 3 recommended roles**
- Get a **4-week learning roadmap** for missing skills
- **Download** a plain-text analysis report
- Resumes are processed in memory / temp files only — nothing is stored permanently

---

## Project Structure

```
ai_resume_analyzer/
|-- app.py                   # Streamlit dashboard (entry point)
|-- resume_parser.py         # PDF/DOCX text extraction
|-- text_cleaner.py          # Text cleaning & normalization
|-- skill_extractor.py       # Skill detection via keyword matching
|-- job_matcher.py           # TF-IDF + cosine similarity matching
|-- roadmap_generator.py     # Rule-based learning roadmap
|-- requirements.txt
|-- README.md
|-- .env                     # Optional API keys (LLM feedback, unused by default)
|-- .gitignore
|
|-- data/
|   |-- job_roles.csv        # Job roles and required skills
|   |-- skill_dictionary.csv # Controlled skill list with categories
|
|-- sample_resumes/          # Sample resume(s) for testing (PII removed)
|-- reports/                 # Generated analysis reports (gitignored)
|-- tests/
|   |-- test_pipeline.py     # Unit tests
|   |-- test_cases.csv       # Manual evaluation tracking sheet
```

---

## Setup

### 1. Clone and install dependencies

```bash
git clone <your-repo-url>
cd ai_resume_analyzer
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the app

```bash
streamlit run app.py
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`).

### 3. Run tests

```bash
pip install pytest
pytest tests/test_pipeline.py -v
```

---

## How It Works (Pipeline)

```
Upload PDF or DOCX resume
        |
Extract resume text        (resume_parser.py)
        |
Clean and normalize text    (text_cleaner.py)
        |
Identify skills             (skill_extractor.py)
        |
Load job-role requirements  (data/job_roles.csv)
        |
Compare resume with each job role
        |
Calculate match scores      (job_matcher.py — TF-IDF + cosine similarity)
        |
Recommend top roles
        |
Show missing skills and learning roadmap (roadmap_generator.py)
```

### Matching approach

- **Beginner approach (implemented by default):** keyword-based skill extraction,
  TF-IDF vectorization of skill sets, cosine similarity, blended with a simple
  skill-overlap ratio for a more intuitive score.
- **Advanced approach (optional, not enabled by default):** spaCy NLP, Sentence
  Transformers for semantic matching, ML classification with labelled data, and
  LLM-generated feedback via a controlled prompt (see `.env` for optional API keys).

---

## Extending the Project

- Add more skills to `data/skill_dictionary.csv`
- Add more roles to `data/job_roles.csv`
- Swap TF-IDF for `sentence-transformers` embeddings in `job_matcher.py` for
  semantic (not just keyword) matching
- Add a FastAPI backend and Docker deployment (see Optional Advanced Features)
- Add resume section detection (education / experience / projects) for more
  precise parsing

---

## Responsible AI

This tool is a **guidance tool, not an automatic hiring or rejection system**:

- Does not score gender, age, religion, nationality, marital status, disability, or photographs
- Evaluates only job-related skills, education, projects, and experience
- Match scores are estimates, not recruiter decisions
- Uploaded resumes are not stored permanently — temp files are deleted after processing
- Missing keywords do not necessarily mean missing ability; scores should be
  interpreted as a starting point for reflection, not a final verdict

---

## Suggested Viva Questions

- How do you extract text from a resume?
- What is TF-IDF?
- What does cosine similarity measure?
- Why can keyword matching miss relevant skills?
- When should you use Sentence Transformers?
- Why should protected attributes be excluded?
- How is the match score calculated?
- What are the limitations of this project?

### Limitations

- Keyword matching can miss synonyms or differently phrased skills (e.g. "ML" vs
  "machine learning" unless both are in the dictionary)
- Cannot judge skill *proficiency*, only presence
- Small, manually curated job-role dataset — may not generalize to niche roles
- No semantic understanding unless the optional Sentence Transformers approach is used

---

## License

For educational use as part of student project guidance material.
