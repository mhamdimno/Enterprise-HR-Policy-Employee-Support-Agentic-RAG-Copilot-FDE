"""Generate the ANMG HR Policy Copilot social/OG image (1200x630).

Run: python docs/make_social_image.py
Outputs:
  docs/anmg-hr-copilot-social.png
  <website>/img/projects/anmg-hr-copilot-social.png  (if the website path exists)
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
ACCENT = (52, 211, 153)
BLUE = (96, 165, 250)
WHITE = (255, 255, 255)
SOFT = (209, 250, 229)
MUTED = (167, 243, 208)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
FALLBACK = Path("/System/Library/Fonts/Helvetica.ttc")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidate = FONT_DIR / name
    path = candidate if candidate.exists() else FALLBACK
    return ImageFont.truetype(str(path), size)


def gradient(w: int, h: int, top: tuple, bottom: tuple) -> Image.Image:
    base = Image.new("RGB", (1, h))
    px = base.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return base.resize((w, h))


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def main() -> None:
    img = gradient(W, H, (11, 46, 42), (10, 107, 91)).convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")

    # Decorative concentric rings (top-right).
    for r in (150, 210, 270):
        draw.ellipse(
            [W - 250 - r, 40 - r, W - 250 + r, 40 + r],
            outline=(28, 92, 82),
            width=2,
        )

    # Left accent bar.
    draw.rectangle([0, 0, 10, H], fill=ACCENT)

    # Eyebrow.
    draw.text((80, 92), "FDE PORTFOLIO  ·  SAUDI HEALTHCARE",
              font=font("Arial Bold.ttf", 22), fill=MUTED)

    # Title.
    draw.text((80, 150), "ANMG HR Policy", font=font("Arial Bold.ttf", 70), fill=WHITE)
    draw.text((80, 228), "Copilot", font=font("Arial Bold.ttf", 70), fill=ACCENT)

    # Subtitle.
    draw.text((82, 330), "Agentic RAG  ·  Qdrant  ·  LangGraph  ·  Groq",
              font=font("Arial.ttf", 28), fill=SOFT)

    # Badges.
    badges = ["Evidence grading", "PII leak layer", "Audited answers"]
    x = 80
    for label in badges:
        f = font("Arial.ttf", 20)
        tw = draw.textlength(label, font=f)
        rounded(draw, [x, 392, x + tw + 44, 444], radius=26,
                fill=(19, 70, 62), outline=(52, 211, 153), width=1)
        draw.text((x + 22, 405), label, font=f, fill=(209, 250, 229))
        x += tw + 60

    # Chat bubble motif (right).
    bx0, by0, bx1, by1 = 760, 292, 1090, 492
    rounded(draw, [bx0, by0, bx1, by1], radius=26, fill=(255, 255, 255, 242))
    rounded(draw, [bx0 - 6, by0 - 6, bx1 + 6, by1 + 6], radius=30,
            outline=(52, 211, 153, 160), width=3)
    draw.text((bx0 + 28, by0 + 30), "Annual leave?", font=font("Arial.ttf", 22),
              fill=(15, 76, 67))
    rounded(draw, [bx0 + 28, by0 + 78, bx1 - 28, by1 - 24], radius=16, fill=(15, 76, 67))
    draw.text((bx0 + 46, by0 + 92), "21 days", font=font("Arial Bold.ttf", 32),
              fill=(52, 211, 153))
    draw.text((bx0 + 46, by0 + 134), "30 after 5 years of service",
              font=font("Arial.ttf", 17), fill=(167, 243, 208))

    # Footer.
    draw.text((80, 548), "Synthetic demo  ·  Al Noor Medical Group (fictional)",
              font=font("Arial.ttf", 19), fill=MUTED)
    draw.text((W - 300, 548), "mhamdimno", font=font("Arial Bold.ttf", 19), fill=MUTED)

    out = Path(__file__).with_name("anmg-hr-copilot-social.png")
    img.convert("RGB").save(out, "PNG", optimize=True)
    print(f"wrote {out}")

    website = Path(
        "/private/var/folders/7d/hc28xgcn45l7_2nj9d2ym27w0000gn/T/opencode/portfolio/"
        "mywebsite/img/projects/anmg-hr-copilot-social.png"
    )
    if website.parent.exists():
        img.convert("RGB").save(website, "PNG", optimize=True)
        print(f"wrote {website}")


if __name__ == "__main__":
    main()
