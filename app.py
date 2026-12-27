"""ResumeIQ - AI Resume Analyzer & Job Matcher."""

import html
import re
import tempfile
from pathlib import Path

import streamlit as st
from langchain_core.callbacks import BaseCallbackHandler

from exports import clean, report_txt, resume_docx


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ASSETS = Path(__file__).parent / "assets"

PAGES = [
    "Dashboard",
    "Analyze Resume",
    "How It Works",
    "About Project",
]

DOCX_MIME = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)

MAX_BYTES = 5 * 1024 * 1024

NODES = [
    "Resume Extraction Node",
    "Job Description Input Node",
    "Candidate Profile Analyzer",
    "Job Requirements Extractor",
    "Resume and Job Match Analyzer",
    "Skill Gap Analyzer",
    "Recommendations Node",
    "Final Resume Generator Node",
    "Resume Fact Checker",
    "Resume Correction Node",
]

SECTIONS = [
    ("Candidate Profile", "candidate_profile"),
    ("Job Requirements", "job_requirements"),
    ("Resume Match Analysis", "match_analysis"),
    ("Skill Gap Analysis", "skill_gaps"),
    ("Recommendations", "recommendations"),
    ("Improved Resume", "final_resume"),
    ("Fact-Check Report", "fact_check_report"),
    ("Corrected Resume", "corrected_resume"),
]

ICONS = {
    "Pending": "○",
    "Running": "◔",
    "Completed": "✓",
    "Failed": "✕",
}


# --------------------------------------------------
# PAGE STYLING
# --------------------------------------------------

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

:root {
    --canvas: #F4F2FA;
    --surface: #FFFFFF;
    --surface-2: #FAF8FF;
    --ink: #181226;
    --ink-2: #554A6B;
    --ink-3: #84789C;
    --line: rgba(88, 54, 138, 0.13);
    --line-strong: rgba(88, 54, 138, 0.24);
    --violet: #5B21B6;
    --violet-2: #7C3AED;
    --violet-soft: rgba(124, 58, 237, 0.10);
    --rail-bg: #171024;
    --rail-bg-2: #221636;
    --rail-line: rgba(255, 255, 255, 0.09);
    --ok: #059669;
    --ok-bg: #ECFDF5;
    --warn: #D97706;
    --warn-bg: #FFFBEB;
    --bad: #DC2626;
    --bad-bg: #FEF2F2;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
}

code, pre, .mono {
    font-family: 'JetBrains Mono', ui-monospace, monospace;
}

/* Main App Canvas */
.stApp {
    background:
        radial-gradient(900px 420px at 78% -6%, rgba(124, 58, 237, 0.13), transparent 60%),
        radial-gradient(700px 380px at 8% 18%, rgba(236, 72, 153, 0.06), transparent 55%),
        var(--canvas);
    color: var(--ink);
}

.block-container {
    max-width: 1220px;
    padding-top: 1.6rem;
    padding-bottom: 4rem;
}

/* Hide noisy Streamlit deploy pill & keep header subtle */
[data-testid="stToolbar"] {
    right: 1rem;
}
header[data-testid="stHeader"] {
    background: transparent;
}

/* Sidebar: High-contrast Obsidian Plum Rail */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--rail-bg) 0%, var(--rail-bg-2) 100%);
    border-right: 1px solid var(--rail-line);
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h5 {
    color: rgba(237, 233, 254, 0.62) !important;
}

[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
    padding-bottom: 0.25rem;
}

[data-testid="stSidebar"] [data-testid="stLogoSpacer"] {
    display: none;
}

.brand-card {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.35rem 0.2rem 1.15rem;
    border-bottom: 1px solid var(--rail-line);
    margin-bottom: 1.1rem;
}

.brand-mark {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: linear-gradient(135deg, #8B5CF6 0%, #4C1D95 100%);
    box-shadow: 0 8px 20px rgba(124, 58, 237, 0.45), inset 0 1px 0 rgba(255,255,255,0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #FFFFFF;
    font-weight: 800;
    font-size: 1.05rem;
    flex-shrink: 0;
}

.brand-title {
    color: #FFFFFF;
    font-size: 1.18rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.1;
}

.brand-sub {
    color: rgba(216, 180, 254, 0.72);
    font-size: 0.66rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-top: 0.2rem;
}

.nav-label {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: rgba(216, 180, 254, 0.55);
    margin: 0.25rem 0 0.55rem 0.25rem;
}

/* Turn radio options into crisp pill nav items */
[data-testid="stSidebar"] .stRadio > div {
    gap: 0.32rem;
}

[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 11px;
    padding: 0.62rem 0.85rem !important;
    margin: 0;
    transition: all 0.16s ease;
    cursor: pointer;
}

[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label > div:first-child {
    display: none;
}

[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label p {
    color: rgba(245, 243, 255, 0.78) !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
}

[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label:hover {
    background: rgba(255, 255, 255, 0.07);
    border-color: rgba(255, 255, 255, 0.10);
}

[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(90deg, rgba(139, 92, 246, 0.28), rgba(124, 58, 237, 0.12));
    border-color: rgba(167, 139, 250, 0.45);
    box-shadow: inset 3px 0 0 #A78BFA;
}

[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label:has(input:checked) p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

.rail-foot {
    margin-top: 2.2rem;
    padding: 0.95rem;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--rail-line);
    color: rgba(233, 213, 255, 0.72);
    font-size: 0.76rem;
    line-height: 1.65;
}

.rail-foot strong {
    color: #FFFFFF;
    font-weight: 700;
}

/* Split Bento Hero */
.hero-bento {
    display: grid;
    grid-template-columns: 1.55fr 0.85fr;
    gap: 1.15rem;
    margin-bottom: 1.85rem;
}

@media (max-width: 960px) {
    .hero-bento {
        grid-template-columns: 1fr;
    }
}

.hero-main {
    background:
        radial-gradient(600px 260px at 88% 12%, rgba(192, 132, 252, 0.34), transparent 60%),
        radial-gradient(480px 300px at 10% 105%, rgba(56, 189, 248, 0.16), transparent 60%),
        linear-gradient(135deg, #140924 0%, #3B126E 55%, #6D28D9 100%);
    border-radius: 24px;
    padding: 2.35rem 2.5rem;
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: 0 24px 50px -18px rgba(30, 10, 62, 0.45);
    color: #FFFFFF;
}

.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.34rem 0.78rem;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #F3E8FF;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 1.1rem;
}

.hero-main h1 {
    color: #FFFFFF !important;
    font-size: clamp(1.95rem, 3.2vw, 2.75rem);
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: -0.035em;
    margin: 0 0 0.9rem 0;
}

.hero-main p {
    color: rgba(243, 232, 255, 0.88) !important;
    font-size: 0.98rem;
    line-height: 1.65;
    margin: 0 0 1.45rem 0;
    max-width: 58ch;
}

.hero-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
}

.hero-tag {
    font-size: 0.77rem;
    font-weight: 600;
    color: #EDE9FE;
    background: rgba(15, 8, 28, 0.35);
    border: 1px solid rgba(255, 255, 255, 0.16);
    padding: 0.34rem 0.75rem;
    border-radius: 9px;
}

.hero-side {
    background: var(--surface);
    border: 1px solid var(--line-strong);
    border-radius: 24px;
    padding: 1.65rem 1.7rem;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 12px 30px -16px rgba(36, 14, 68, 0.16);
}

.hero-side-title {
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--violet);
    margin-bottom: 0.9rem;
}

.spec-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.68rem 0;
    border-bottom: 1px dashed var(--line);
    font-size: 0.86rem;
}

.spec-row:last-child {
    border-bottom: none;
    padding-bottom: 0;
}

.spec-k {
    color: var(--ink-2);
    font-weight: 500;
}

.spec-v {
    color: var(--ink);
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
}

/* Section Headers */
.sec-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 1rem;
    margin: 1.85rem 0 0.85rem;
}

.section-heading {
    color: var(--ink);
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    margin: 1.65rem 0 0.15rem;
}

.section-description {
    color: var(--ink-3);
    font-size: 0.9rem;
    margin-bottom: 1rem;
}

/* Bento Feature Cards */
.bento-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    margin-bottom: 0.5rem;
}

@media (max-width: 860px) {
    .bento-grid {
        grid-template-columns: 1fr;
    }
}

.bento-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 20px;
    padding: 1.35rem 1.4rem;
    position: relative;
    overflow: hidden;
    transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
}

.bento-card::before {
    content: "";
    position: absolute;
    inset: 0 0 auto 0;
    height: 3px;
    background: linear-gradient(90deg, var(--violet), #A855F7, #EC4899);
    opacity: 0.75;
}

.bento-card:hover {
    transform: translateY(-2px);
    border-color: var(--line-strong);
    box-shadow: 0 14px 30px -18px rgba(59, 18, 110, 0.25);
}

.bento-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.85rem;
}

.bento-icon {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: var(--violet-soft);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
}

.bento-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--ink-3);
    font-weight: 600;
}

.bento-title {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--ink);
    margin-bottom: 0.3rem;
}

.bento-desc {
    font-size: 0.84rem;
    line-height: 1.55;
    color: var(--ink-2);
}

/* Bordered Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 20px;
    box-shadow: 0 6px 22px -16px rgba(36, 14, 68, 0.16);
}

/* File Uploader Dropzone */
[data-testid="stFileUploader"] section {
    background: linear-gradient(180deg, #FAF8FF 0%, #F4EFFD 100%);
    border: 1.5px dashed rgba(124, 58, 237, 0.38);
    border-radius: 16px;
    padding: 1.15rem;
}

[data-testid="stFileUploader"] section:hover {
    border-color: var(--violet-2);
    background: #F1EBFB;
}

/* Textarea */
.stTextArea textarea {
    border-radius: 14px;
    border: 1px solid var(--line-strong);
    background: var(--surface-2);
    color: var(--ink);
    font-size: 0.9rem;
    line-height: 1.6;
    padding: 0.9rem 1rem;
}

.stTextArea textarea:focus {
    border-color: var(--violet-2);
    box-shadow: 0 0 0 4px rgba(124, 58, 237, 0.14);
    background: #FFFFFF;
}

/* Buttons */
.stButton button,
.stDownloadButton button {
    border-radius: 13px;
    font-weight: 700;
    font-size: 0.93rem;
    min-height: 3.1rem;
    transition: all 0.16s ease;
}

.stButton button[kind="primary"],
.stDownloadButton button[kind="primary"] {
    background: linear-gradient(135deg, #4C1D95 0%, #7C3AED 100%);
    border: 1px solid rgba(255, 255, 255, 0.16);
    color: #FFFFFF;
    box-shadow: 0 12px 24px -10px rgba(91, 33, 182, 0.55);
}

.stButton button[kind="primary"]:hover,
.stDownloadButton button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 16px 28px -10px rgba(91, 33, 182, 0.68);
}

.stButton button[kind="secondary"],
.stDownloadButton button[kind="secondary"] {
    background: var(--surface);
    border: 1px solid var(--line-strong);
    color: var(--ink);
}

.stButton button[kind="secondary"]:hover,
.stDownloadButton button[kind="secondary"]:hover {
    background: var(--surface-2);
    border-color: var(--violet-2);
}

/* Readiness Strip */
.ready-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    margin: 0.6rem 0 0.85rem;
}

.ready-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.8rem;
    font-weight: 600;
    padding: 0.38rem 0.8rem;
    border-radius: 999px;
    border: 1px solid var(--line);
    background: var(--surface);
    color: var(--ink-2);
}

.ready-chip.ok {
    background: var(--ok-bg);
    border-color: rgba(5, 150, 105, 0.3);
    color: var(--ok);
}

/* Workflow Nodes */
@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 0 0 rgba(124, 58, 237, 0.28); }
    50% { box-shadow: 0 0 0 6px rgba(124, 58, 237, 0.06); }
}

.node {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 1rem;
    padding: 0.82rem 1.15rem;
    margin: 0.42rem 0;
    border-radius: 14px;
    background: var(--surface);
    border: 1px solid var(--line);
    border-left: 4px solid #CBD5E1;
    font-size: 0.9rem;
}

.node-name {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.node-idx {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: var(--ink-3);
    font-weight: 600;
}

.node-status {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    padding: 0.24rem 0.65rem;
    border-radius: 999px;
    background: #F1EEF8;
    color: var(--ink-3);
}

.node.Running {
    border-left-color: var(--violet-2);
    border-color: rgba(124, 58, 237, 0.4);
    background: #F7F2FF;
    color: var(--ink);
    font-weight: 700;
    animation: pulseGlow 1.7s infinite;
}
.node.Running .node-status {
    background: var(--violet-2);
    color: #FFFFFF;
}

.node.Completed {
    border-left-color: var(--ok);
    background: var(--ok-bg);
    border-color: rgba(5, 150, 105, 0.25);
}
.node.Completed .node-status {
    background: #D1FAE5;
    color: var(--ok);
}

.node.Failed {
    border-left-color: var(--bad);
    background: var(--bad-bg);
    border-color: rgba(220, 38, 38, 0.28);
    color: var(--bad);
}
.node.Failed .node-status {
    background: #FEE2E2;
    color: var(--bad);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.35rem;
    background: var(--surface);
    padding: 0.38rem;
    border-radius: 15px;
    border: 1px solid var(--line);
    flex-wrap: wrap;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 11px;
    font-weight: 600;
    font-size: 0.84rem;
    padding: 0.48rem 0.85rem;
    color: var(--ink-2);
    border: none !important;
}

.stTabs [data-baseweb="tab"]:hover {
    background: var(--surface-2);
    color: var(--violet);
}

.stTabs [aria-selected="true"] {
    background: var(--rail-bg) !important;
    color: #FFFFFF !important;
}

.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

/* Results Header & Cards */
.results-header {
    background:
        radial-gradient(500px 220px at 95% 20%, rgba(124, 58, 237, 0.16), transparent 60%),
        linear-gradient(135deg, #FFFFFF 0%, #F5EFFE 100%);
    border: 1px solid var(--line-strong);
    border-radius: 22px;
    padding: 1.8rem 2.1rem;
    margin: 0.6rem 0 1.35rem;
}

.results-pill {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--violet);
    background: var(--violet-soft);
    padding: 0.28rem 0.7rem;
    border-radius: 999px;
    margin-bottom: 0.65rem;
}

.results-header h2 {
    color: var(--ink);
    font-size: 1.75rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    margin: 0 0 0.3rem 0;
}

.results-header p {
    color: var(--ink-2);
    margin: 0;
    font-size: 0.94rem;
}

.result-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 19px;
    padding: 1.3rem 1.4rem;
    min-height: 126px;
    box-shadow: 0 8px 22px -16px rgba(24, 18, 38, 0.2);
}

.result-card-label {
    font-family: 'JetBrains Mono', monospace;
    color: var(--ink-3);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    margin-bottom: 0.55rem;
}

.result-card-value {
    color: var(--ink);
    font-size: 1.85rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.1;
}

.result-card-note {
    color: var(--ink-3);
    font-size: 0.78rem;
    margin-top: 0.45rem;
}

.results-subheading {
    color: var(--ink);
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 1.8rem 0 0.2rem;
}

.results-caption {
    color: var(--ink-3);
    font-size: 0.88rem;
    margin-bottom: 0.95rem;
}

/* How It Works Step Badge */
.step-badge {
    width: 44px;
    height: 44px;
    border-radius: 13px;
    background: var(--rail-bg);
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    font-size: 0.92rem;
    display: flex;
    align-items: center;
    justify-content: center;
}

/* Metrics */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 1.1rem 1.25rem;
}

[data-testid="stMetricLabel"] {
    color: var(--ink-3);
    font-weight: 700;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

[data-testid="stMetricValue"] {
    color: var(--violet);
    font-weight: 800;
}

.small-note {
    color: var(--ink-3);
    font-size: 0.83rem;
    margin-top: 0.35rem;
}
</style>
"""


# --------------------------------------------------
# MODEL OUTPUT MONITOR
# --------------------------------------------------

class TruncationWatch(BaseCallbackHandler):

    def __init__(self):
        self.nodes = NODES
        self.run_nodes = {}
        self.problems = {}
        self.finish_reasons = {}

    def on_chat_model_start(
        self, serialized, messages, *, run_id, metadata=None, **kwargs
    ):
        node = (metadata or {}).get(
            "langgraph_node", "Unknown node"
        )
        self.run_nodes[run_id] = node

    def on_llm_end(self, response, *, run_id, **kwargs):

        node = self.run_nodes.get(run_id, "Unknown node")

        try:
            generation = response.generations[0][0]

            reason = (generation.generation_info or {}).get(
                "finish_reason"
            )

            if not reason and hasattr(generation, "message"):
                reason = generation.message.response_metadata.get(
                    "finish_reason"
                )

            self.finish_reasons[node] = reason

            content = (
                generation.message.content
                if hasattr(generation, "message")
                else generation.text
            )

            if not content:
                self.problems[node] = "empty"

            elif reason == "length":
                self.problems[node] = "cut off"

        except Exception as error:
            print(
                f"Could not inspect response for {node}: {error}"
            )


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

def reset():
    version = st.session_state.get("version", 0) + 1
    st.session_state.clear()
    st.session_state.version = version


# --------------------------------------------------
# INPUT VALIDATION
# --------------------------------------------------

def request_run():

    state = st.session_state

    upload = state.get("upload")
    jd = state.get("jd", "").strip()

    errors = []

    if not upload:
        errors.append(
            "Please upload your resume first."
        )

    else:
        name, data = upload
        suffix = Path(name).suffix.lower()

        if not data:
            errors.append("The uploaded file is empty.")

        elif len(data) > MAX_BYTES:
            errors.append(
                "Your resume must be 5 MB or smaller."
            )

        elif suffix == ".pdf" and b"%PDF" not in data[:1024]:
            errors.append(
                "This file is not a valid PDF."
            )

        elif suffix == ".docx" and not data.startswith(b"PK"):
            errors.append(
                "This file is not a valid DOCX."
            )

    if not jd:
        errors.append(
            "Please paste the job description."
        )

    state.errors = errors

    if not errors:

        for key in (
            "result",
            "failure",
            "problems",
            "statuses",
            "finish_reasons",
        ):
            state.pop(key, None)

        state.run_requested = True
        state.page = "Analyze Resume"


# --------------------------------------------------
# ERROR HANDLING
# --------------------------------------------------

def friendly_error(error: Exception) -> str:

    text = str(error)
    low = text.lower()

    if "groq_api_key" in low:
        return (
            "GROQ_API_KEY is missing. Add it to your .env file."
        )

    if (
        "401" in low
        or "invalid api key" in low
        or "invalid_api_key" in low
    ):
        return (
            "Groq rejected the API key. Check your .env file."
        )

    if (
        "rate limit" in low
        or "rate_limit" in low
        or "429" in low
    ):
        return (
            "Groq's rate limit was reached. Wait a few minutes "
            "and try again."
        )

    if (
        "413" in low
        or "too large" in low
        or "context_length" in low
    ):
        return (
            "The resume and job description are too large "
            "for Groq. Try a shorter job description."
        )

    if "no readable text" in low:
        return (
            "No readable text was found. Scanned resumes "
            "are not supported."
        )

    if "connection" in low or "timed out" in low:
        return (
            "Could not reach Groq. Check your internet connection."
        )

    return f"{type(error).__name__}: {text[:300]}"


# --------------------------------------------------
# WORKFLOW VISUALIZATION
# --------------------------------------------------

def draw_nodes(box, statuses):

    rows = "".join(
        f'<div class="node {statuses[n]}">'
        f'<div class="node-name">'
        f'<span class="node-idx">{i:02d}</span>'
        f'<span>{html.escape(n)}</span>'
        f'</div>'
        f'<span class="node-status">{ICONS[statuses[n]]} {statuses[n]}</span>'
        f'</div>'
        for i, n in enumerate(NODES, 1)
    )

    box.markdown(
        rows,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# LANGGRAPH EXECUTION
# --------------------------------------------------

def run_analysis():

    state = st.session_state

    name, data = state.upload

    statuses = dict.fromkeys(
        NODES, "Pending"
    )

    bar = st.progress(
        0.0,
        text="Initializing ResumeIQ..."
    )

    st.caption(
        "Your resume is being analyzed through the "
        "10-node LangGraph workflow."
    )

    box = st.empty()

    draw_nodes(box, statuses)

    watch = TruncationWatch()
    result = {}
    path = None

    try:

        from resume import app as workflow

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=Path(name).suffix.lower()
        ) as tmp:

            path = tmp.name
            tmp.write(data)

        inputs = {
            "resume_file_path": path,
            "job_description": state.jd
        }

        for mode, event in workflow.stream(
            inputs,
            config={"callbacks": [watch]},
            stream_mode=["tasks", "updates"]
        ):

            if mode == "updates":

                for update in event.values():
                    result.update(update or {})

                continue

            node = event["name"]

            if "input" in event:
                statuses[node] = "Running"

            else:
                statuses[node] = (
                    "Failed"
                    if event.get("error")
                    else "Completed"
                )

            done = list(
                statuses.values()
            ).count("Completed")

            bar.progress(
                done / len(NODES),
                text=(
                    f"{done} of {len(NODES)} "
                    "workflow steps completed"
                )
            )

            draw_nodes(box, statuses)

        missing = [
            title
            for title, key in SECTIONS
            if not result.get(key, "").strip()
        ]

        if missing:
            raise ValueError(
                "The model returned no text for: "
                + ", ".join(missing)
            )

        state.result = result
        state.problems = watch.problems
        state.finish_reasons = watch.finish_reasons
        state.source_name = name

    except Exception as error:

        statuses = {
            n: (
                "Failed" if s == "Running" else s
            )
            for n, s in statuses.items()
        }

        draw_nodes(box, statuses)

        state.failure = friendly_error(error)

        state.finish_reasons = watch.finish_reasons

    finally:

        state.statuses = statuses

        if path:
            Path(path).unlink(missing_ok=True)


# --------------------------------------------------
# TEXT AND RESULT HELPERS
# --------------------------------------------------

def markdown(text):

    st.markdown(
        clean(text).replace("$", r"\$")
    )


def match_percentage(text):

    plain = re.sub(
        r"[*_#|]",
        " ",
        clean(text)
    )

    found = re.search(
        r"(?:overall|match percentage)"
        r"[^%]{0,120}?"
        r"(\d{1,3}(?:\s*[-–]\s*\d{1,3})?)\s*%",
        plain,
        re.I
    )

    return f"{found[1]}%" if found else None


def fact_status(text):

    found = re.search(
        r"Overall Status\W*"
        r"(PASS|NEEDS REVISION)\b"
        r"(?!\s*(?:or|/))",
        clean(text),
        re.I
    )

    return found[1].upper() if found else None


# --------------------------------------------------
# DOWNLOADS
# --------------------------------------------------

def resume_download(
    title,
    key,
    problems,
    primary=False
):

    node = {
        "final_resume": NODES[7],
        "corrected_resume": NODES[9]
    }[key]

    if node in problems:

        st.warning(
            f"This resume was {problems[node]} by the model. "
            "Its download is disabled. Run the analysis again."
        )

        return

    st.download_button(
        f"Download {title} (DOCX)",
        resume_docx(
            st.session_state.result[key]
        ),
        f"{key}.docx",
        DOCX_MIME,
        key=f"dl_{key}",
        type="primary" if primary else "secondary",
        on_click="ignore"
    )


# --------------------------------------------------
# RESULTS DASHBOARD
# --------------------------------------------------

def show_results():

    state = st.session_state
    result = state.result
    problems = state.problems

    st.markdown(
        """
        <div class="results-header">
            <div class="results-pill">Pipeline Complete · Fact-Checked</div>
            <h2>Resume Analysis Report</h2>
            <p>
                Your personalized career intelligence report
                is ready. Explore your profile, job compatibility,
                skill gaps and resume improvements.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption(f"Analyzed document: **{state.source_name}**")

    score = match_percentage(result["match_analysis"])
    status = fact_status(result["fact_check_report"])
    completed = list(state.statuses.values()).count("Completed")

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.markdown(
            f"""
            <div class="result-card" style="border-top: 3px solid #7C3AED;">
                <div class="result-card-label">RESUME MATCH SCORE</div>
                <div class="result-card-value">{html.escape(score or "Not stated")}</div>
                <div class="result-card-note">AI-generated compatibility estimate</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        status_color = (
            "#059669" if status == "PASS"
            else "#D97706" if status == "NEEDS REVISION"
            else "#5B21B6"
        )

        st.markdown(
            f"""
            <div class="result-card" style="border-top: 3px solid {status_color};">
                <div class="result-card-label">RESUME FACT CHECK</div>
                <div class="result-card-value" style="color:{status_color}">
                    {html.escape(status or "Review report")}
                </div>
                <div class="result-card-note">Verification against your original resume</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="result-card" style="border-top: 3px solid #0F172A;">
                <div class="result-card-label">WORKFLOW COMPLETION</div>
                <div class="result-card-value">{completed}/10</div>
                <div class="result-card-note">LangGraph workflow nodes completed</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    if problems:
        st.warning(
            "Some model outputs may be incomplete: "
            + "; ".join(
                f"{node} ({why})"
                for node, why in problems.items()
            )
        )

    st.markdown(
        '<div class="results-subheading">Detailed Analysis</div>'
        '<div class="results-caption">Explore the insights generated by each stage of ResumeIQ.</div>',
        unsafe_allow_html=True
    )

    tabs = st.tabs([
        "👤 Profile",
        "🎯 Requirements",
        "📊 Match",
        "🔍 Skill Gaps",
        "💡 Recommendations",
        "📄 Improved Resume",
        "🛡️ Fact Check",
        "✅ Corrected Resume"
    ])

    for tab, (title, key) in zip(tabs, SECTIONS):

        with tab:

            with st.container(
                border=True,
                key=f"card_{key}"
            ):

                st.markdown(f"### {title}")

                if key == "fact_check_report":

                    if status == "PASS":
                        st.success(
                            "PASS: The checker reported no claims "
                            "needing revision."
                        )

                    elif status == "NEEDS REVISION":
                        st.warning(
                            "NEEDS REVISION: Review the claims "
                            "identified by the fact checker."
                        )

                    else:
                        st.info(
                            "The report did not state a clear "
                            "overall status."
                        )

                if key == "corrected_resume":

                    st.info(
                        "This version has not been fact-checked "
                        "a second time. Compare it with your "
                        "original resume before submitting it."
                    )

                    resume_download(
                        "Corrected Resume",
                        key,
                        problems,
                        primary=True
                    )

                markdown(result[key])

                if key == "final_resume":

                    st.caption(
                        "This is the draft before the correction "
                        "stage. Prefer the Corrected Resume version."
                    )

                    resume_download(
                        "Improved Resume",
                        key,
                        problems
                    )

    st.divider()

    st.markdown(
        '<div class="results-subheading">Export Your Analysis</div>'
        '<div class="results-caption">Save your resume improvements and analysis report.</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2, gap="medium")

    with left:

        if problems:
            st.warning(
                "The complete report is unavailable because "
                "some model outputs are incomplete."
            )

        else:
            st.download_button(
                "📥 Download Complete Report (TXT)",
                report_txt(result, SECTIONS),
                "resumeiq_report.txt",
                "text/plain",
                on_click="ignore",
                width="stretch"
            )

    with right:

        st.button(
            "↻ Start New Analysis",
            on_click=reset,
            width="stretch"
        )

    if state.get("finish_reasons"):

        with st.expander("Technical Execution Details"):

            st.write(
                "Model finish reasons:",
                state.finish_reasons
            )


# --------------------------------------------------
# DASHBOARD HERO
# --------------------------------------------------

def hero():
    st.markdown(
        """
        <div class="hero-bento">
            <div class="hero-main">
                <div class="hero-eyebrow">⚡ AI Career Intelligence</div>
                <h1>Build a stronger resume.<br>Land the right interview.</h1>
                <p>
                    Benchmark your resume against any job description, expose skill gaps,
                    and generate a fact-checked, job-targeted DOCX ready for submission.
                </p>
                <div class="hero-tags">
                    <span class="hero-tag">10-Node LangGraph</span>
                    <span class="hero-tag">Claim Fact-Checker</span>
                    <span class="hero-tag">DOCX & TXT Export</span>
                </div>
            </div>
            <div class="hero-side">
                <div>
                    <div class="hero-side-title">Pipeline Specs</div>
                    <div class="spec-row"><span class="spec-k">Engine</span><span class="spec-v">Groq + LangGraph</span></div>
                    <div class="spec-row"><span class="spec-k">Formats</span><span class="spec-v">PDF · DOCX</span></div>
                    <div class="spec-row"><span class="spec-k">Max Size</span><span class="spec-v">5.0 MB</span></div>
                    <div class="spec-row"><span class="spec-k">Verification</span><span class="spec-v">2-Pass Check</span></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

def dashboard():

    state = st.session_state

    version = state.get("version", 0)

    hero()

    st.markdown(
        """
        <div class="bento-grid">
            <div class="bento-card">
                <div class="bento-top">
                    <div class="bento-icon">📄</div>
                    <span class="bento-num">01 / EXTRACT</span>
                </div>
                <div class="bento-title">Resume Intelligence</div>
                <div class="bento-desc">Parses profile signals, education, impact metrics, and core competencies.</div>
            </div>
            <div class="bento-card">
                <div class="bento-top">
                    <div class="bento-icon">🎯</div>
                    <span class="bento-num">02 / ALIGN</span>
                </div>
                <div class="bento-title">Job Matching</div>
                <div class="bento-desc">Scores alignment against role requirements and flags weak or missing skills.</div>
            </div>
            <div class="bento-card">
                <div class="bento-top">
                    <div class="bento-icon">🛡️</div>
                    <span class="bento-num">03 / VERIFY</span>
                </div>
                <div class="bento-title">Fact-Checked Rewrite</div>
                <div class="bento-desc">Rewrites your resume for the target role and audits claims against your source.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-heading">Start Your Analysis</div>'
        '<div class="section-description">Provide both inputs below to launch the 10-node LangGraph pipeline.</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(
        2,
        gap="large"
    )

    with left:

        with st.container(
            border=True,
            height=360,
            key="card_upload"
        ):

            st.markdown("#### 📄 Upload Your Resume")

            st.caption(
                "Supported formats: PDF and DOCX. Maximum size: 5 MB."
            )

            def keep_upload():

                file = state[f"file_{version}"]

                state.upload = (
                    (file.name, file.getvalue())
                    if file
                    else None
                )

                state.errors = []

            st.file_uploader(
                "Choose your resume",
                type=["pdf", "docx"],
                key=f"file_{version}",
                on_change=keep_upload
            )

            if state.get("upload"):

                name, data = state.upload

                st.success(
                    f"✓ {name} — {len(data) / 1024:.0f} KB"
                )

            else:

                st.markdown(
                    '<div class="small-note">'
                    'Your resume has not been uploaded yet.'
                    '</div>',
                    unsafe_allow_html=True
                )

    with right:

        with st.container(
            border=True,
            height=360,
            key="card_jd"
        ):

            st.markdown("#### 🎯 Job Description")

            st.caption(
                "Paste the job description for the role you want."
            )

            def keep_jd():

                state.jd = state[f"jd_{version}"]

            st.text_area(
                "Job description",
                value=state.get("jd", ""),
                height=230,
                key=f"jd_{version}",
                on_change=keep_jd,
                label_visibility="collapsed",
                placeholder=(
                    "Paste the complete job description here...\n\n"
                    "Include responsibilities, required skills, "
                    "qualifications and preferred experience."
                )
            )

    has_file = bool(state.get("upload"))
    has_jd = bool(state.get("jd", "").strip())

    st.markdown(
        f"""
        <div class="ready-strip">
            <span class="ready-chip {"ok" if has_file else ""}">
                {"✓" if has_file else "○"} Resume {"attached" if has_file else "required"}
            </span>
            <span class="ready-chip {"ok" if has_jd else ""}">
                {"✓" if has_jd else "○"} Job description {"ready" if has_jd else "required"}
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.button(
        "✨  Analyze My Resume",
        type="primary",
        width="stretch",
        on_click=request_run
    )

    st.caption(
        "Your resume text and job description are sent to Groq "
        "for AI processing."
    )

    for error in state.get("errors", []):
        st.error(error)

    if "result" in state:

        st.info(
            "Your latest analysis is available under Analyze Resume."
        )

        st.button(
            "Reset Analysis",
            on_click=reset
        )

    else:

        st.markdown(
            '<div class="small-note">'
            'No analysis has been performed yet. '
            'Upload your resume and add a job description to begin.'
            '</div>',
            unsafe_allow_html=True
        )


# --------------------------------------------------
# ANALYZE PAGE
# --------------------------------------------------

def analyze_page():

    state = st.session_state

    st.markdown(
        '<div class="section-heading">Resume Analysis</div>'
        '<div class="section-description">'
        'Track your AI workflow and explore your results.'
        '</div>',
        unsafe_allow_html=True
    )

    if state.pop("run_requested", False):

        st.markdown(
            '<style>'
            '[data-stale="true"] {display:none !important;}'
            '</style>',
            unsafe_allow_html=True
        )

        progress = st.empty()

        with progress.container():

            run_analysis()

        if "result" in state:

            progress.empty()
            show_results()

        else:

            show_failure()

    elif "result" in state:

        show_results()

    elif "failure" in state:

        draw_nodes(
            st.empty(),
            state.statuses
        )

        show_failure()

    else:

        st.info(
            "No analysis available yet. Start from the Dashboard."
        )

        st.button(
            "Go to Dashboard",
            on_click=lambda: state.update(
                page="Dashboard"
            )
        )


# --------------------------------------------------
# FAILURE PAGE
# --------------------------------------------------

def show_failure():

    st.error(
        st.session_state.get(
            "failure",
            "The analysis did not finish."
        )
    )

    left, right = st.columns(2)

    left.button(
        "Try Again",
        type="primary",
        on_click=request_run
    )

    right.button(
        "Reset Analysis",
        on_click=reset
    )

    reasons = st.session_state.get(
        "finish_reasons",
        {}
    )

    if reasons:

        with st.expander("Technical execution details"):

            st.write(
                "Model finish reasons:",
                reasons
            )


# --------------------------------------------------
# HOW IT WORKS PAGE
# --------------------------------------------------

def how_it_works():

    st.markdown(
        '<div class="section-heading">How ResumeIQ Works</div>'
        '<div class="section-description">'
        'A sequential 10-node workflow built using LangGraph.'
        '</div>',
        unsafe_allow_html=True
    )

    steps = [
        (
            "📄",
            "Reads the text from your PDF or DOCX."
        ),
        (
            "📝",
            "Checks that the job description is provided."
        ),
        (
            "👤",
            "Extracts your candidate profile."
        ),
        (
            "🎯",
            "Identifies the job requirements."
        ),
        (
            "🔍",
            "Compares your profile with the job."
        ),
        (
            "📊",
            "Identifies missing or weakly demonstrated skills."
        ),
        (
            "💡",
            "Suggests improvements and an action plan."
        ),
        (
            "✍️",
            "Generates a job-targeted resume draft."
        ),
        (
            "🛡️",
            "Checks generated claims against your original resume."
        ),
        (
            "✅",
            "Corrects unsupported claims using the fact-check report."
        )
    ]

    for i, (node, step) in enumerate(
        zip(NODES, steps),
        1
    ):

        with st.container(
            border=True,
            key=f"workflow_step_{i}"
        ):

            left, right = st.columns(
                [1, 13],
                vertical_alignment="center"
            )

            left.markdown(
                f'<div class="step-badge">{i:02d}</div>',
                unsafe_allow_html=True
            )

            right.markdown(
                f"**{node}**"
            )

            right.caption(step)

    st.divider()

    st.markdown("### Technology Stack")

    tech1, tech2, tech3, tech4 = st.columns(4)

    tech1.metric("Workflow", "LangGraph")
    tech2.metric("LLM Framework", "LangChain")
    tech3.metric("Model Provider", "Groq")
    tech4.metric("Frontend", "Streamlit")


# --------------------------------------------------
# ABOUT PAGE
# --------------------------------------------------

def about():

    st.markdown(
        '<div class="section-heading">About ResumeIQ</div>'
        '<div class="section-description">'
        'An AI-powered resume analysis and job matching project.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown("### 📄 ResumeIQ")

        st.write(
            "ResumeIQ is an AI Resume Analyzer and Job Matcher "
            "that evaluates a candidate's resume against a "
            "specific job description."
        )

        st.write(
            "It uses a sequential LangGraph workflow to extract "
            "candidate information, analyze job requirements, "
            "identify skill gaps, generate resume improvements "
            "and verify generated claims."
        )

    st.markdown("### Built With")

    st.markdown(
        """
        - **Python** — Core programming language
        - **LangGraph** — Workflow orchestration
        - **LangChain** — LLM integration
        - **Groq** — LLM inference
        - **Streamlit** — Interactive frontend
        - **PyMuPDF** — PDF text extraction
        - **python-docx** — DOCX processing
        """
    )

    st.markdown("### Important Disclaimer")

    st.info(
        "Resume match scores and recommendations are AI-generated "
        "estimates. They do not guarantee interviews or job offers. "
        "Always review the generated resume and verify every claim "
        "before submitting it."
    )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

st.set_page_config(
    page_title="ResumeIQ | AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    CSS,
    unsafe_allow_html=True
)

# Display logo only when the asset exists.
logo_path = ASSETS / "logo.svg"

if logo_path.exists():
    st.logo(
        str(logo_path),
        size="large"
    )

# Sidebar

with st.sidebar:

    st.markdown(
        """
        <div class="brand-card">
            <div class="brand-mark">R</div>
            <div>
                <div class="brand-title">ResumeIQ</div>
                <div class="brand-sub">Career Intelligence</div>
            </div>
        </div>
        <div class="nav-label">Workspace</div>
        """,
        unsafe_allow_html=True
    )

    st.radio(
        "Navigation",
        PAGES,
        key="page",
        label_visibility="collapsed"
    )

    st.markdown(
        """
        <div class="rail-foot">
            <strong>Engine</strong><br>
            LangGraph · LangChain · Groq<br><br>
            <strong>Output</strong><br>
            Fact-Checked DOCX & Report
        </div>
        """,
        unsafe_allow_html=True
    )


# Route pages

page_functions = {
    "Dashboard": dashboard,
    "Analyze Resume": analyze_page,
    "How It Works": how_it_works,
    "About Project": about
}

page_functions[
    st.session_state.page
]()
