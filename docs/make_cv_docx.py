"""Generate the CV-ready DOCX for the ANMG HR Policy Copilot project.

Run: python docs/make_cv_docx.py
Output: docs/ANMG_HR_Policy_Copilot_CV.docx
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

OUT = Path(__file__).with_name("ANMG_HR_Policy_Copilot_CV.docx")

ACCENT = RGBColor(0x0A, 0x6B, 0x5B)
MUTED = RGBColor(0x55, 0x55, 0x55)


def heading(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text.upper())
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = ACCENT
    p.space_after = Pt(4)
    return p


def body(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(4)
    return p


def bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
    p.add_run(text)
    return p


def main():
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("Al Noor Medical Group — HR Policy Copilot")
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = ACCENT

    sub = doc.add_paragraph()
    r = sub.add_run(
        "Independent FDE portfolio project · Saudi healthcare HR simulation · 2026"
    )
    r.italic = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = MUTED

    note = doc.add_paragraph()
    r = note.add_run(
        "Synthetic data only. Al Noor Medical Group is a fictional three-branch Saudi "
        "hospital network; this is a self-initiated portfolio project, not real client "
        "work and not a production system."
    )
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = MUTED

    heading(doc, "Summary")
    body(
        doc,
        "Agentic RAG HR policy copilot for a fictional Saudi hospital network — "
        "LangGraph routing, Qdrant retrieval, evidence grading and a layered "
        "PII leak-prevention/security design.",
    )

    heading(doc, "Project")
    body(
        doc,
        "Built an end-to-end Agentic RAG copilot for the HR function of a simulated "
        "three-branch Saudi hospital network. The agent routes employee questions, "
        "retrieves from a private Qdrant knowledge base of Saudi HR policy "
        "(annual/sick/Hajj/maternity leave, Eid and public holidays, GOSI, "
        "end-of-service benefits, Iqama, Nitaqat, PDPL), grades its own evidence, "
        "falls back to Tavily web search only when internal knowledge is weak, "
        "rewrites weak queries, and returns grounded answers with a visible, "
        "audited decision trace.",
    )

    heading(doc, "Security & leak prevention")
    body(
        doc,
        "A dependency-free guardrail layer blocks prompt injection and secret "
        "extraction, redacts PII/secrets before data reaches a third-party LLM, "
        "screens documents at ingestion, blocks system-prompt leakage, and writes "
        "every decision to a security audit table.",
    )

    heading(doc, "Evaluation")
    body(
        doc,
        "Mixed guardrail + live agent harness: 14/14 synthetic cases with zero PII "
        "leaks, plus an 8/8 guardrail unit test suite.",
    )

    heading(doc, "Stack")
    body(
        doc,
        "Python, LangGraph, FastAPI, Qdrant, Groq (gpt-oss-20b), HuggingFace "
        "all-MiniLM-L6-v2, Tavily, SQLite, HTML/CSS/JS, Docker.",
    )

    heading(doc, "Skills")
    body(
        doc,
        "Forward Deployed Engineering · Agentic RAG · healthcare HR domain "
        "(Saudi Labor Law, GOSI, Nitaqat context) · retrieval evaluation · "
        "AI security & data-leak prevention · audit and human-in-the-loop design.",
    )

    heading(doc, "Links")
    bullet(doc, "https://github.com/mhamdimno/tawseem", "Tawseem — AI insurance-claims reconciliation: ")
    bullet(doc, "https://github.com/mhamdimno/mywebsite", "Portfolio / website: ")

    doc.save(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
