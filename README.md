## Live Demo

🚀 **Try ResumeIQ:** https://resumeiq-adishi.streamlit.app
# ResumeIQ – AI Resume Analyzer & Job Matcher

An AI-powered resume analysis application built using **Python, LangGraph, LangChain, Groq and Streamlit**.

ResumeIQ analyzes a candidate's resume against a target job description, identifies skill gaps, evaluates job compatibility, generates personalized recommendations, and creates an improved job-targeted resume with fact-checking.

---

## Application Preview

### Dashboard
![ResumeIQ Dashboard](screenshots/dashboard.png)

### Job Requirements Analysis
![Job Requirements](screenshots/job_requirements.png)

### Resume–Job Match Analysis
![Match Analysis](screenshots/match_analysis.png)

### Skill Gap Analysis
![Skill Gap Analysis](screenshots/skill_gap_analysis.png)

### Personalized Recommendations
![Recommendations](screenshots/recommendations.png)

### Improved Resume
![Improved Resume](screenshots/improved_resume.png)

---

## Key Features

- **Resume Extraction:** Upload resumes in PDF and DOCX formats.
- **Candidate Profile Analysis:** Extract candidate information, education, experience and skills.
- **Job Requirements Extraction:** Identify important qualifications and skills from a job description.
- **Resume–Job Matching:** Evaluate alignment between the candidate's profile and target role.
- **Skill Gap Analysis:** Identify missing or insufficiently demonstrated skills.
- **Personalized Recommendations:** Generate suggestions to improve job readiness.
- **Targeted Resume Generation:** Create an improved resume tailored to the target job.
- **Resume Fact-Checking:** Check generated content against the original resume.
- **Resume Correction:** Correct issues identified during fact-checking.
- **Export Options:** Download the generated resume in DOCX and analysis report in TXT format.

---

## LangGraph Workflow

ResumeIQ uses a sequential **10-node LangGraph workflow** to analyze resumes and generate job-specific insights.

| Step | Node | Description |
|---|---|---|
| 1 | Resume Extraction | Extract text from the uploaded resume |
| 2 | Job Description Input | Receive the target job description |
| 3 | Candidate Profile Analyzer | Analyze candidate details and qualifications |
| 4 | Job Requirements Extractor | Extract skills and requirements from the JD |
| 5 | Resume–Job Match Analyzer | Evaluate candidate-job alignment |
| 6 | Skill Gap Analyzer | Identify missing or insufficient skills |
| 7 | Recommendations Node | Generate personalized improvement suggestions |
| 8 | Final Resume Generator | Generate a job-targeted resume |
| 9 | Resume Fact Checker | Check generated content against the source resume |
| 10 | Resume Correction Node | Correct issues identified during fact-checking |

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangGraph | Multi-step AI workflow orchestration |
| LangChain | LLM integration |
| Groq API | Large language model inference |
| Streamlit | Interactive web application |
| PyMuPDF | PDF text extraction |
| python-docx | DOCX processing |

---

## Project Structure

```text
resume-analyzer/
│
├── app.py                  # Streamlit frontend
├── resume.py               # LangGraph workflow
├── exports.py              # DOCX and TXT exports
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── assets/
│   └── logo.svg
│
├── screenshots/
│   ├── dashboard.png
│   ├── job_requirements.png
│   ├── match_analysis.png
│   ├── skill_gap_analysis.png
│   ├── recommendations.png
│   └── improved_resume.png
│
└── .streamlit/
    └── config.toml
```

---

## Run Locally

### Prerequisites

- Python 3.10 or higher
- Groq API key

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd resume-analyzer
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```bash
cp .env.example .env
```

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

### 5. Run the application

```bash
streamlit run app.py
```

Open the application at:

http://localhost:8501

### Optional: Run the workflow from the terminal

```bash
python resume.py path/to/resume.pdf
```

---

## Known Limitations

- DOCX text inside tables, text boxes and headers is not extracted by the current implementation.
- Scanned or image-only PDFs are not supported.
- The corrected resume is not fact-checked again. Review it carefully before using or submitting it.

---

## Future Improvements

- Skill gap visualization
- Improved document extraction
- Additional resume formats
- More detailed job compatibility insights

---

## Author

**Adishi Singh**

[GitHub](https://github.com/AdishiSingh) · [LinkedIn](https://linkedin.com/in/adishi-singh)
