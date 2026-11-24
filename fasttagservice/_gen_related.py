#!/usr/bin/env python3
"""Cross-link the blog guides and point each service page at its guide.

Before this, every blog post had one inbound link (the /blog/ index card) and
the service pages never linked to the guide that explains them. Each post now
carries a "Related guides" block of three other posts plus the matching
service CTA, and each service page's hero gets a "Guide:" line, so the guides
get links from the commercial pages and vice versa.

Card titles, blurbs and icons are lifted from the /blog/ index at build time,
so a post renamed there is renamed here too.

Idempotent: both blocks live between HTML markers and are replaced wholesale.
Run after _gen_citylinks.py (the related block sits just above the city grid)
and before _clean_urls.py.
"""
import pathlib, re, html

# post -> (three related posts, service CTA href, service CTA label)
RELATED = {
    "how-to-recharge-fastag": (
        ["fastag-blacklisted-what-to-do", "fastag-not-working-at-toll-plaza", "fastag-annual-pass-explained"],
        "/services/fastag-recharge", "Recharge your FASTag now"),
    "fastag-blacklisted-what-to-do": (
        ["fastag-not-working-at-toll-plaza", "fastag-kyc-documents-guide", "how-to-recharge-fastag"],
        "/services/fastag-replacement", "Get the blacklist cleared"),
    "fastag-not-working-at-toll-plaza": (
        ["fastag-blacklisted-what-to-do", "how-to-recharge-fastag", "fastag-vehicle-classes-explained"],
        "/services/fastag-status-check", "Check your FASTag status"),
    "fastag-kyc-documents-guide": (
        ["fastag-blacklisted-what-to-do", "fastag-not-working-at-toll-plaza", "fastag-for-commercial-vehicles-and-fleets"],
        "/services/fastag-kyc-update", "Update your FASTag KYC"),
    "fastag-annual-pass-explained": (
        ["fastag-vehicle-classes-explained", "how-to-recharge-fastag", "fastag-for-commercial-vehicles-and-fleets"],
        "/services/fastag-annual-pass", "Activate the annual pass"),
    "fastag-vehicle-classes-explained": (
        ["fastag-annual-pass-explained", "fastag-for-commercial-vehicles-and-fleets", "fastag-kyc-documents-guide"],
        "/services/new-fastag", "Get a new FASTag"),
    "fastag-for-commercial-vehicles-and-fleets": (
        ["fastag-vehicle-classes-explained", "fastag-kyc-documents-guide", "fastag-annual-pass-explained"],
        "/services/new-fastag", "FASTag for your fleet"),
}

# service page -> guides it should point at
SERVICE_GUIDES = {
    "services/new-fastag.html": ["fastag-kyc-documents-guide", "fastag-vehicle-classes-explained"],
    "services/fastag-recharge.html": ["how-to-recharge-fastag"],
    "services/fastag-kyc-update.html": ["fastag-kyc-documents-guide"],
    "services/fastag-replacement.html": ["fastag-blacklisted-what-to-do"],
    "services/fastag-annual-pass.html": ["fastag-annual-pass-explained"],
    "services/fastag-status-check.html": ["fastag-not-working-at-toll-plaza", "fastag-blacklisted-what-to-do"],
}

R_START, R_END = "<!-- related:start -->", "<!-- related:end -->"
G_START, G_END = "<!-- guide:start -->", "<!-- guide:end -->"

# ---- lift card copy from the blog index ------------------------------------
idx = pathlib.Path("blog/index.html").read_text()
CARDS = {}
for card in re.findall(r'<div class="bcard">(.*?)</div>\s*</div>', idx, re.S):
    icon = re.search(r'#(i-[a-z-]+)"', card).group(1)
    title = re.search(r"<h3>(.*?)</h3>", card, re.S).group(1).strip()
    blurb = re.search(r"<p>(.*?)</p>", card, re.S).group(1).strip()
    slug = re.search(r'href="/blog/([a-z0-9-]+)"', card).group(1)
    CARDS[slug] = (icon, title, blurb)
missing = set(RELATED) - set(CARDS)
assert not missing, f"not on the blog index: {missing}"


def _replace_block(s, start, end, block, insert_before):
    if start in s and end in s:
        i, j = s.index(start), s.index(end) + len(end)
        return s[:i] + block + s[j:]
    k = s.index(insert_before)
    return s[:k] + block + "\n\n" + s[k:]


def rcard(slug):
    icon, title, blurb = CARDS[slug]
    return (f'            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#{icon}"/></svg></div>'
            f'<h3>{title}</h3><p>{blurb}</p><a href="/blog/{slug}">Read guide</a></div>')


# ---- blog posts: related guides -------------------------------------------
n = 0
for slug, (others, cta_href, cta_label) in RELATED.items():
    p = pathlib.Path(f"blog/{slug}.html")
    s = p.read_text()
    block = "\n".join([
        R_START,
        '<section class="section">',
        '    <div class="container">',
        '        <div class="section-head center"><span class="eyebrow">Keep reading</span><h2 class="section-title">Related FASTag guides</h2></div>',
        '        <div class="related">',
        *[rcard(o) for o in others],
        '        </div>',
        f'        <p class="center" style="margin-top:26px"><a href="{cta_href}" class="btn btn-primary">{cta_label}</a>'
        f' <a href="/blog/" class="btn btn-outline">All guides</a></p>',
        '    </div>',
        '</section>',
        R_END,
    ])
    out = _replace_block(s, R_START, R_END, block, "<!-- citylinks:start -->")
    if out != s:
        p.write_text(out); n += 1
print(f"related block on {n} blog posts (of {len(RELATED)})")

# ---- service pages: Guide line under the language line ---------------------
m = 0
for rel, slugs in SERVICE_GUIDES.items():
    p = pathlib.Path(rel)
    s = p.read_text()
    links = " &nbsp;·&nbsp; ".join(f'<a href="/blog/{g}">{CARDS[g][1]}</a>' for g in slugs)
    line = f'{G_START}<p class="fineprint langline">Read the guide: {links}</p>{G_END}'
    if G_START in s:
        i, j = s.index(G_START), s.index(G_END) + len(G_END)
        out = s[:i] + line + s[j:]
    else:
        # the hero already carries one fineprint langline (Hindi links); sit under it
        lang = re.search(r'<p class="fineprint langline"[^>]*>.*?</p>', s, re.S)
        assert lang, rel
        out = s[:lang.end()] + "\n" + " " * 8 + line + s[lang.end():]
    if out != s:
        p.write_text(out); m += 1
print(f"guide line on {m} service pages (of {len(SERVICE_GUIDES)})")
