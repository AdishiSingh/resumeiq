# ResumeIQ

Streamlit frontend for the 10-node LangGraph resume analyzer (`resume.py`).

## Run on macOS (Python 3.10+)

```bash
cd resume-analyzer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # only if you have no .env yet; add your Groq key
streamlit run app.py
```

Open http://localhost:8501. If you already have a `.env`, keep it and put it in this folder.

Terminal test without the UI: `python resume.py path/to/resume.pdf`

## Files

- `app.py`: UI, live node progress, results
- `exports.py`: DOCX and TXT downloads
- `resume.py`: your workflow. Changes: `reasoning_effort="low"`, and the sample run
  only executes when the file is run directly, with the resume path as an argument
- `.streamlit/config.toml`, `assets/logo.svg`: theme and logo

## Known limits

- DOCX resumes: text in tables, text boxes and headers is not read by `resume.py`.
  Use a PDF if your DOCX has those.
- Scanned (image-only) PDFs are not supported.
- The corrected resume is not fact-checked again. Read it before sending.
