"""Render the ANMG HR Policy Copilot architecture diagram.

Deterministic Pillow render so every label stays crisp (no AI text artefacts).

Run: python docs/make_architecture.py
Outputs: docs/architecture.png (+ website copy if present)
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 2000, 1500

BG = (247, 250, 249)
WHITE = (255, 255, 255)
INK = (23, 33, 31)
MUTED = (95, 110, 106)
TEAL = (15, 76, 67)
TEAL_DARK = (11, 46, 42)
ACCENT = (16, 185, 129)
SOFT = (209, 250, 229)
BORDER = (214, 226, 222)
ARROW = (120, 145, 139)
PANEL = (240, 247, 244)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
FALLBACK = Path("/System/Library/Fonts/Helvetica.ttc")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    p = FONT_DIR / name
    return ImageFont.truetype(str(p if p.exists() else FALLBACK), size)


ARIAL = lambda s: font("Arial.ttf", s)
BOLD = lambda s: font("Arial Bold.ttf", s)


def rr(d, box, radius, **kw):
    d.rounded_rectangle(box, radius=radius, **kw)


def tag(d, x, y, text, color=TEAL):
    f = BOLD(12)
    tw = d.textlength(text, font=f)
    w = tw + 22
    rr(d, [x, y, x + w, y + 24], 12, fill=(236, 253, 245), outline=color, width=1)
    d.text((x + 11, y + 5), text, font=f, fill=color)
    return w


def box(x, y, w, h, title, lines=(), label=None, accent=TEAL, tag_right=True):
    d = DRAW
    rr(d, [x, y, x + w, y + h], 16, fill=WHITE, outline=BORDER, width=2)
    rr(d, [x, y, x + 8, y + h], 4, fill=accent)
    if label and tag_right:
        tw = d.textlength(label, font=BOLD(12)) + 22
        tag(d, x + w - tw - 18, y + 16, label, color=accent)
    d.text((x + 28, y + 16), title, font=BOLD(24), fill=TEAL_DARK)
    ly = y + 56
    for line in lines:
        d.text((x + 28, ly), line, font=ARIAL(17), fill=MUTED)
        ly += 27
    return (x, y, w, h)


def arrow(x1, y1, x2, y2, color=ARROW, width=3, head=11, both=False):
    d = DRAW
    d.line([x1, y1, x2, y2], fill=color, width=width)
    a = math.atan2(y2 - y1, x2 - x1)
    for px, py, ang in ((x2, y2, a), (x1, y1, a + math.pi)) if both else ((x2, y2, a),):
        p1 = (px - head * math.cos(ang - 0.42), py - head * math.sin(ang - 0.42))
        p2 = (px - head * math.cos(ang + 0.42), py - head * math.sin(ang + 0.42))
        d.polygon([(px, py), p1, p2], fill=color)


def pill_label(x, y, text, anchor="la"):
    d = DRAW
    f = ARIAL(14)
    tw = d.textlength(text, font=f)
    px = x - tw - 12 if anchor == "ra" else x + 12
    rr(d, [px - 7, y - 3, px + tw + 7, y + 19], 10, fill=WHITE)
    d.text((px, y), text, font=f, fill=MUTED)


def step(n, y, title, detail):
    d = DRAW
    x, w, h = 676, 648, 42
    rr(d, [x, y, x + w, y + h], 10, fill=PANEL, outline=BORDER, width=1)
    d.ellipse([x + 12, y + 10, x + 34, y + 32], fill=TEAL)
    nf = BOLD(13)
    nw = d.textlength(str(n), font=nf)
    d.text((x + 23 - nw / 2, y + 13), str(n), font=nf, fill=WHITE)
    d.text((x + 46, y + 11), title, font=BOLD(17), fill=TEAL_DARK)
    f = ARIAL(14)
    tw = d.textlength(detail, font=f)
    d.text((x + w - 16 - tw, y + 13), detail, font=f, fill=MUTED)


def main():
    global DRAW
    img = Image.new("RGB", (W, H), BG)
    DRAW = ImageDraw.Draw(img)
    d = DRAW

    # Header
    d.text((70, 40), "FDE PORTFOLIO  ·  SAUDI HEALTHCARE", font=BOLD(18), fill=ACCENT)
    d.text((70, 72), "ANMG HR Policy Copilot — System Architecture", font=BOLD(40), fill=TEAL_DARK)
    d.text((72, 128), "Synthetic demo for a fictional three-branch Saudi hospital network  ·  LangGraph · Qdrant · Groq",
           font=ARIAL(19), fill=MUTED)
    d.rectangle([70, 164, 330, 168], fill=ACCENT)

    CX = 1000
    # Request path (center column)
    box(640, 200, 720, 84, "Employee / HR user",
        ["Asks HR policy questions · uploads HR documents"], label="CLIENT")
    box(640, 316, 720, 84, "Web UI",
        ["HTML/CSS/JS · chat, decision trace, security status"], label="FRONTEND")
    box(640, 432, 720, 112, "FastAPI service",
        ["POST /api/chat  ·  POST /api/ingest", "GET /api/security  ·  GET /api/health"], label="API")
    box(640, 576, 720, 100, "Input guard",
        ["Blocks prompt injection + secret extraction · detects PII for redaction"], label="SECURITY")

    # LangGraph box
    lx, ly, lw, lh = 640, 708, 720, 430
    rr(d, [lx, ly, lx + lw, ly + lh], 18, fill=(252, 253, 252), outline=ACCENT, width=3)
    d.text((lx + 28, ly + 16), "LangGraph Agentic RAG controller", font=BOLD(24), fill=TEAL_DARK)
    tag(d, lx + lw - 150, ly + 16, "AGENT", color=ACCENT)
    d.text((lx + 28, ly + 50), "conditional routing · bounded retries · evidence grading",
           font=ARIAL(15), fill=MUTED)

    steps = [
        ("Route question", "HR policy vs. casual chat"),
        ("Retrieve private KB", "Qdrant · top-k chunks · PII masked"),
        ("Grade evidence", "GOOD / WEAK decision"),
        ("Web fallback", "Tavily · only if evidence is WEAK"),
        ("Grade / rewrite", "retry with a rewritten query"),
        ("Generate answer", "grounded · cites private KB or web"),
    ]
    py = ly + 80
    for i, (t, det) in enumerate(steps):
        step(i + 1, py, t, det)
        if i < len(steps) - 1:
            arrow(CX, py + 42, CX, py + 60, width=2, head=6)
        py += 60

    box(640, 1170, 720, 96, "Output guard",
        ["Redacts PII/secrets · blocks system-prompt leakage"], label="SECURITY")
    box(640, 1298, 720, 96, "Grounded answer + decision trace",
        ["Returned to the user · every decision written to audit"], label="OUTPUT", accent=ACCENT)

    # Vertical arrows down the request path
    for y1, y2 in [(284, 316), (400, 432), (544, 576), (676, 708), (1138, 1170), (1266, 1298)]:
        arrow(CX, y1, CX, y2)

    # Left column
    box(70, 470, 500, 190, "Ingestion pipeline",
        ["HR document upload (PDF / Markdown)",
         "PII + secret scan (leak layer)",
         "chunk · embed · upsert",
         "→ Qdrant, with PII removed"], label="INGEST")
    box(70, 760, 500, 180, "Qdrant vector store",
        ["Private ANMG HR knowledge base",
         "HuggingFace all-MiniLM-L6-v2 · 384-d",
         "namespace: company-hr-kb",
         "13 synthetic policy chunks"], label="DATA")

    arrow(320, 660, 320, 752)

    # Left-bottom: layered controls
    box(70, 990, 500, 250, "Security controls (layered)",
        ["Input: injection / secret extraction blocked",
         "Context: PII masked before any LLM call",
         "Output: redaction + system-prompt leak block",
         "Ingestion: documents scanned before indexing",
         "Audit: every decision in security_events"], label="SECURITY", accent=TEAL)

    # Right column
    box(1400, 470, 530, 180, "Evaluation harness",
        ["evals/run_eval.py · evals/cases.jsonl",
         "guardrail + live agent cases",
         "14/14 passed · 0 PII leaks",
         "runs offline or against the live API"], label="EVAL")
    box(1400, 730, 530, 160, "Groq LLM",
        ["openai/gpt-oss-20b",
         "routing · evidence grading",
         "query rewriting · answer generation"], label="LLM")
    box(1400, 930, 530, 130, "Tavily web search",
        ["fallback only when private",
         "evidence is WEAK · labelled external"], label="FALLBACK")
    box(1400, 1100, 530, 160, "SQLite audit",
        ["data/audit.db",
         "query decisions + security_events",
         "every guardrail action recorded"], label="AUDIT")

    # Cross links (double-headed where the agent both reads and writes)
    arrow(570, 850, 632, 850, both=True)
    arrow(1368, 810, 1392, 810, both=True)
    arrow(1368, 995, 1392, 995, both=True)
    arrow(1368, 1218, 1392, 1180)

    # Footer
    d.line([70, 1438, W - 70, 1438], fill=BORDER, width=1)
    d.text((70, 1450), "Al Noor Medical Group is fictional · all policies, employees and figures are synthetic · not legal or HR advice",
           font=ARIAL(15), fill=MUTED)
    d.text((W - 70 - d.textlength("mhamdimno · github.com/mhamdimno/mywebsite", font=ARIAL(15)), 1450),
           "mhamdimno · github.com/mhamdimno/mywebsite", font=ARIAL(15), fill=MUTED)

    out = Path(__file__).with_name("architecture.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}")

    website = Path(
        "/private/var/folders/7d/hc28xgcn45l7_2nj9d2ym27w0000gn/T/opencode/portfolio/"
        "mywebsite/img/projects/anmg-hr-copilot-architecture.png"
    )
    if website.parent.exists():
        img.save(website, "PNG", optimize=True)
        print(f"wrote {website}")


if __name__ == "__main__":
    main()
