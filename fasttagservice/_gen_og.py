#!/usr/bin/env python3
"""Generate a per-page Open Graph image.

Every page shared the same og-image.png, so a link to the Ayodhya page and a
link to the recharge page looked identical in a WhatsApp preview -- which is
where most of this site's links actually get shared. Each page now gets a card
carrying its own title and section.

Build-time only: the TTFs live in the scratchpad, not in the repo, and nothing
here ships except the PNGs.
"""
import pathlib, re, html, textwrap
from PIL import Image, ImageDraw, ImageFont

import os, sys
# Build-time assets (PlusJakartaSans-800.ttf, PlusJakartaSans-400.ttf, logo512.png). Point
# OG_ASSETS at a folder holding them to re-render the cards; without them this
# script only (re)wires each page to the card already in assets/og/, which is
# what a routine regeneration needs anyway.
S = os.environ.get("OG_ASSETS", "/private/tmp/claude-501/-Users-vivekmishra--claude-spares-spare-SQ5BoG/c2343b7b-a784-49ce-928e-5678e213e1c2/scratchpad/og-assets")
RENDER = all(os.path.exists(S + "/" + f) for f in ("PlusJakartaSans-800.ttf", "PlusJakartaSans-400.ttf", "logo512.png"))
if RENDER:
    MONT = ImageFont.truetype(S + "/PlusJakartaSans-800.ttf", 62)
    MONT_S = ImageFont.truetype(S + "/PlusJakartaSans-800.ttf", 27)
    POP = ImageFont.truetype(S + "/PlusJakartaSans-400.ttf", 29)
    POP_S = ImageFont.truetype(S + "/PlusJakartaSans-400.ttf", 25)
else:
    print("OG_ASSETS not found - not re-rendering cards, only wiring existing ones", file=sys.stderr)

# 2026-11 redesign palette: surface grey, white card, navy ink, brand green.
BG, CARD, LINE, INK, MID, ACCENT = ((244, 246, 245), (255, 255, 255), (221, 227, 224),
                                    (16, 32, 43), (92, 104, 110), (11, 110, 58))
LOGO = Image.open(S + "/logo512.png").convert("RGBA").resize((92, 92), Image.LANCZOS) if RENDER else None

SECTION = [("cities/", "Service area"), ("states/", "Statewide"), ("services/", "Service"),
           ("banks/", "FASTag by bank"), ("blog/", "Guide"), ("tools/", "Tool"), ("help/", "Hindi me")]


def section_for(rel):
    if rel in ("pune.html",):
        return "Service area"
    if rel == "pricing.html":
        return "Charges"
    for pre, label in SECTION:
        if rel.startswith(pre):
            return label
    return "FASTag Service"


def clean_title(t):
    t = html.unescape(re.sub(r"\s+", " ", t)).strip()
    for sep in (" — ", " | ", " - "):
        if sep in t:
            t = t.split(sep)[0]
            break
    return t


out_dir = pathlib.Path("assets/og"); out_dir.mkdir(parents=True, exist_ok=True)
pages = [p for p in pathlib.Path(".").rglob("*.html")
         if not p.as_posix().startswith(("assets/",)) and p.name != "404.html"]
made = 0
for p in (sorted(pages) if RENDER else []):
    rel = p.as_posix()
    src = p.read_text()
    m = re.search(r"<title>(.*?)</title>", src, re.S)
    if not m:
        continue
    title = clean_title(m.group(1))
    img = Image.new("RGB", (1200, 630), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([48, 48, 1152, 582], fill=CARD, outline=LINE, width=3)
    d.rectangle([48, 48, 1152, 56], fill=ACCENT)
    img.paste(LOGO, (96, 104), LOGO)
    d.text((206, 118), "FASTagService.in", font=MONT_S, fill=INK)
    d.text((206, 152), "Issue · Recharge · KYC", font=POP_S, fill=MID)
    d.text((96, 252), section_for(rel).upper(), font=POP_S, fill=ACCENT)
    lines = textwrap.wrap(title, width=26)[:3]
    y = 294
    for ln in lines:
        d.text((96, y), ln, font=MONT, fill=INK)
        y += 74
    d.text((96, 508), "New FASTag · Recharge · KYC · Replacement · E-challan",
           font=POP, fill=MID)
    name = ("index" if rel == "index.html" else rel[:-5].replace("/", "-")) + ".png"
    img.save(out_dir / name, "PNG", optimize=True)
    made += 1
total = sum(f.stat().st_size for f in out_dir.glob("*.png"))
print(f"{made} OG images, {total/1024/1024:.1f} MB total, avg {total//max(made,1)//1024} KB")

# point each page at its own card
import sys
n = 0
for p in sorted(pages):
    rel = p.as_posix()
    name = ("index" if rel == "index.html" else rel[:-5].replace("/", "-")) + ".png"
    if not (out_dir / name).exists():
        continue
    url = "https://fasttagservice.in/assets/og/" + name
    s = src = p.read_text()
    s = re.sub(r'(<meta property="og:image" content=")[^"]*(">)', r'\g<1>' + url + r'\g<2>', s)
    s = re.sub(r'(<meta name="twitter:image" content=")[^"]*(">)', r'\g<1>' + url + r'\g<2>', s)
    if '<meta property="og:image:width"' not in s:
        s = s.replace('<meta property="og:image" content="' + url + '">',
                      '<meta property="og:image" content="' + url + '">\n'
                      '    <meta property="og:image:width" content="1200">\n'
                      '    <meta property="og:image:height" content="630">', 1)
    if s != src:
        p.write_text(s); n += 1
print(f"og:image wired on {n} pages")
