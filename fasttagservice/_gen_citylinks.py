#!/usr/bin/env python3
"""Inject city-link blocks into the hand-written service and blog pages.

Before this, most city pages had 1-3 inbound internal links: the /cities/ hub,
their state page, and whichever handful of neighbours happened to name them.
The footer strip made it worse by pointing every page at the same six priority
cities. Service and blog pages linked no cities at all.

Each service page now links the priority cities plus a rotating slice of the
long tail, with anchor text describing that service in that city. Each blog post
links a different slice. Between the two partitions every city picks up at least
two more inbound links, with descriptive anchors rather than bare city names.

Idempotent: blocks live between HTML markers and are replaced wholesale.
"""
import pathlib, re, importlib.util, sys, io

_buf, sys.stdout = sys.stdout, io.StringIO()
spec = importlib.util.spec_from_file_location("gc", "_gen_city.py")
gc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gc)
sys.stdout = _buf
CITIES = gc.CITIES

START, END = "<!-- citylinks:start -->", "<!-- citylinks:end -->"

PRIORITY = ["pune", "mumbai", "noida", "ambedkar-nagar", "ahmedabad", "vadodara", "mehsana", "patan"]

SERVICES = [
 ("services/new-fastag.html",          "New FASTag in {name}",          "New FASTag, city by city"),
 ("services/fastag-recharge.html",     "FASTag recharge in {name}",     "FASTag recharge, city by city"),
 ("services/fastag-kyc-update.html",   "FASTag KYC in {name}",          "FASTag KYC, city by city"),
 ("services/fastag-replacement.html",  "FASTag replacement in {name}",  "Replacement and blacklist removal, city by city"),
 ("services/fastag-annual-pass.html",  "Annual pass in {name}",         "Annual pass help, city by city"),
 ("services/fastag-status-check.html", "FASTag status check in {name}", "Status and balance checks, city by city"),
 ("services/e-challan.html",           "E-challan check in {name}",     "E-challan lookups, city by city"),
]

BLOGS = sorted(p.as_posix() for p in pathlib.Path("blog").glob("*.html")
               if p.name != "index.html")

SERVICE_LEAD = ("Everything on this page applies to any vehicle in India. These are the cities "
                "where we have written up the local toll detail as well — the plazas you actually "
                "pass, the corridors and the RTO series.")
BLOG_LEAD = ("This guide applies wherever you drive. For the local detail — which plazas you pass, "
             "which corridors are distance-tolled and what the RTO series means — start with your city.")


def href(slug):
    return "/pune" if slug == "pune" else f"/cities/fastag-{slug}"


def block(slugs, anchor_tpl, heading, lead, eyebrow="Service areas"):
    by = {c["slug"]: c for c in CITIES}
    chips = "\n".join(
        f'                <a class="area" href="{href(s)}">'
        f'<svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg>'
        f'{anchor_tpl.format(name=by[s]["name"])}</a>'
        for s in slugs if s in by)
    return f'''{START}
<section class="section" style="background:var(--bg-2)">
    <div class="container">
        <div class="section-head center">
            <span class="eyebrow">{eyebrow}</span>
            <h2 class="section-title">{heading}</h2>
            <p class="section-lead">{lead}</p>
        </div>
        <div class="area-grid">
{chips}
        </div>
        <p class="center" style="margin-top:26px">
            <a href="/cities/" class="btn btn-outline">All {len(CITIES)} cities</a>
            <a href="/states/" class="btn btn-outline">Browse by state</a>
        </p>
    </div>
</section>
{END}

'''


def inject(relpath, html):
    p = pathlib.Path(relpath)
    s = p.read_text()
    if START in s:
        s = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n*", "", s, flags=re.S)
    anchor = '<section class="section" id="faq">' if '<section class="section" id="faq">' in s \
        else '<footer class="footer">'
    assert s.count(anchor) == 1, f"{relpath}: anchor {anchor!r} x{s.count(anchor)}"
    p.write_text(s.replace(anchor, html + anchor, 1))


tail = [c["slug"] for c in CITIES if c["slug"] not in PRIORITY]
n_s, n_b = len(SERVICES), len(BLOGS)

for i, (rel, anchor_tpl, heading) in enumerate(SERVICES):
    slugs = PRIORITY + tail[i::n_s]
    inject(rel, block(slugs, anchor_tpl, heading, SERVICE_LEAD))

for i, rel in enumerate(BLOGS):
    # a different slice than the service partition, so the two do not overlap
    slugs = tail[(i * 3 + 1) % n_b::n_b][:14]
    inject(rel, block(slugs, "FASTag in {name}", "Where we cover this", BLOG_LEAD,
                      eyebrow="Your city"))

print(f"city-link blocks injected into {n_s} service pages and {n_b} blog posts")
