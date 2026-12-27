"""Turn the workflow's Markdown-style text into downloadable files."""
import io
import re

from docx import Document
from docx.shared import Inches, Pt

# Characters LLMs often emit that some fonts and applicant trackers mishandle
_CHARS = str.maketrans({"\u2010": "-", "\u2011": "-", "\u202f": " ", "\u00a0": " ", "\u200b": ""})


def clean(text: str) -> str:
    text = re.sub(r"^\s*```\w*\s*$", "", text or "", flags=re.M)
    return re.sub(r"<br\s*/?>", "; ", text).translate(_CHARS).strip()


def _add_runs(paragraph, text: str) -> None:
    """Keep **bold** as bold; drop other inline Markdown markers."""
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                  lambda m: m[1] if m[1] in m[2] else f"{m[1]} ({m[2]})", text)
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        part = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", part).replace("`", "")
        if part:
            paragraph.add_run(part).bold = bool(i % 2)


def resume_docx(markdown: str) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.left_margin = section.right_margin = Inches(0.75)
    section.top_margin = section.bottom_margin = Inches(0.65)
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    rows = []

    def flush_table():
        if not rows:
            return
        table = doc.add_table(rows=len(rows), cols=max(map(len, rows)))
        table.style = "Table Grid"
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                _add_runs(table.cell(r, c).paragraphs[0], value)
        rows.clear()

    for line in clean(markdown).splitlines():
        line = line.strip()
        if line.startswith("|") and line.endswith("|"):
            if not re.fullmatch(r"[|\s:-]+", line):
                rows.append([cell.strip() for cell in line.strip("|").split("|")])
            continue
        flush_table()
        if not line or re.fullmatch(r"[-*_]{3,}", line):
            continue
        if heading := re.match(r"(#{1,6})\s+(.*)", line):
            _add_runs(doc.add_heading(level=min(len(heading[1]), 3)), heading[2].strip("*"))
        elif bullet := re.match(r"[-*•]\s+(.*)", line):
            _add_runs(doc.add_paragraph(style="List Bullet"), bullet[1])
        else:
            _add_runs(doc.add_paragraph(), line)
    flush_table()

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def report_txt(result: dict, sections: list) -> bytes:
    parts = ["RESUMEIQ - COMPLETE ANALYSIS REPORT"]
    for title, key in sections:
        parts.append(f"\n{'=' * 64}\n{title.upper()}\n{'=' * 64}\n{clean(result[key])}")
    # BOM so that older editors still read it as UTF-8
    return "\n".join(parts).encode("utf-8-sig")
