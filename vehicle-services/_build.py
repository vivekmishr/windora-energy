#!/usr/bin/env python3
"""Build the vehicle services static site.

Every page is generated from this one file so the brand, domain, phone number
and prices live in exactly one place. Change SITE or PRICES, then run:

    python3 vehicle-services/_build.py

Pages are written as folder/index.html, so URLs are clean (/services/rc-check/)
on Cloudflare Pages, Netlify, Render or any static host with no rewrite rules.
"""
from __future__ import annotations

import json
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Configuration: the only values that should need editing.
# ---------------------------------------------------------------------------
SITE = {
    "name": "VahanDesk",                  # placeholder brand until the domain is final
    "domain": "vahandesk.in",             # placeholder domain: change here, rebuild
    "tagline": "RC · CHALLAN · FASTAG",
    "phone": "+91 94521 81700",
    "tel": "+919452181700",
    "wa": "919452181700",
    "email": "support@vahandesk.in",
    "fastag_url": "https://fasttagservice.in/",
    "hours": "8 am to 9 pm, all 7 days",
    "operator": "FASTag Service",         # the business that runs this site
    # False until the real domain is connected: every page is noindex and
    # robots.txt blocks crawlers, so the placeholder name never gets indexed.
    "launched": False,
}

# Customer prices in rupees, inclusive of GST. Provider cost is tracked in the
# admin backend, never on the public site.
PRICES = {"rc": 49, "challan": 49, "report": 79}

BASE = f"https://{SITE['domain']}"


def _asset_version() -> str:
    """Short content hash so a changed CSS/JS file gets a new URL and is never served stale."""
    import hashlib
    h = hashlib.sha256()
    for rel in ("assets/css/site.css", "assets/css/admin.css", "assets/js/site.js"):
        h.update((OUT / rel).read_bytes())
    return h.hexdigest()[:8]


V = _asset_version()
TODAY = date.today().isoformat()

# ---------------------------------------------------------------------------
# Icons (one inline sprite per page, referenced with <use href="#i-...">)
# ---------------------------------------------------------------------------
ICONS = {
    "wa": '<path d="M3 21l1.6-4.6A8.5 8.5 0 1 1 8 19.6z"/><path d="M9 9.5c.3 2 2.2 4.2 5 5l1.2-1.3 2 1-.5 1.6c-3.6.5-8.3-3.6-8.2-7.6L10 7l1 2-1 1"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    "rc": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 10h6M7 14h4M16 10h1M16 14h1"/>',
    "challan": '<path d="M4 2v20l3-2 3 2 2-2 2 2 3-2 3 2V2l-3 2-3-2-2 2-2-2-3 2z"/><path d="M8 9h8M8 13h6"/>',
    "report": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
    "tag": '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8z"/><circle cx="7" cy="7" r="1.5"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "umbrella": '<path d="M22 12a10 10 0 0 0-20 0z"/><path d="M12 12v7a2 2 0 0 0 4 0"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 4 13c0-6 6-10 16-10 0 10-4 16-9 17z"/><path d="M4 21c3-5 6-8 10-10"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 0 0 5 5L22 14l-8 8-2.3-2.3a4 4 0 0 0-5-5L2 10l8-8z"/>',
    "rupee": '<path d="M6 3h12M6 8h12M14 21 6 13h3a5 5 0 0 0 0-10"/>',
    "id": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M6 16c.6-1.4 1.7-2 3-2s2.4.6 3 2M15 9h3M15 13h3"/>',
    "swap": '<path d="M16 3l4 4-4 4M20 7H4M8 21l-4-4 4-4M4 17h16"/>',
    "copy": '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="m9 15 2 2 4-4"/>',
    "folder": '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/>',
}


def sprite() -> str:
    symbols = "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items())
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{symbols}</svg>'


def icon(name: str) -> str:
    return f'<svg class="icon" aria-hidden="true"><use href="#i-{name}"/></svg>'


def wa_url(text: str) -> str:
    from urllib.parse import quote
    return f"https://wa.me/{SITE['wa']}?text={quote(text)}"


# ---------------------------------------------------------------------------
# Services catalogue
# ---------------------------------------------------------------------------
LIVE = [
    {"slug": "rc-check", "key": "rc", "icon": "rc", "name": "RC check",
     "short": "Registration details, owner (masked), validity and blacklist status.",
     "service": "RC check", "form": "RC check"},
    {"slug": "challan-check", "key": "challan", "icon": "challan", "name": "Challan check",
     "short": "Pending and paid e-challans with offence, date, place and amount.",
     "service": "Challan check", "form": "challan check"},
    {"slug": "vehicle-report", "key": "report", "icon": "report", "name": "Full vehicle report",
     "short": "RC + challans + insurance, PUC and fitness dates in one PDF.",
     "service": "Full vehicle report", "form": "full vehicle report"},
]

SOON = [
    ("umbrella", "Insurance status", "Is the policy active, insurer and expiry date."),
    ("leaf", "PUC status", "Pollution certificate validity before a checkpoint finds it."),
    ("wrench", "Fitness certificate", "Fitness validity for commercial and older vehicles."),
    ("rupee", "Road tax", "Tax paid-up-to date and the state it was paid in."),
    ("id", "Driving licence check", "Licence validity and vehicle classes, with the holder's consent."),
]

ASSIST = [
    ("swap", "RC transfer help", "Ownership transfer paperwork after buying or selling."),
    ("copy", "Duplicate RC help", "Lost or damaged RC: forms, FIR copy and RTO steps."),
    ("file", "NOC help", "No-objection certificate for moving a vehicle to another state."),
    ("umbrella", "Insurance renewal", "Compare and renew through a licensed insurance partner."),
    ("folder", "Document help", "Hypothecation removal, address change and other RTO work."),
]

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
NAV = [("/", "Home"), ("/services/", "Services"), ("/pricing/", "Pricing"),
       ("/sample-report/", "Sample report"), ("/contact/", "Contact")]


def header() -> str:
    links = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap nav">
    <a class="logo" href="/" aria-label="{SITE['name']} home"><img src="/assets/img/logo.svg" alt="" width="36" height="36"><span><b>{SITE['name']}</b><small>{SITE['tagline']}</small></span></a>
    <nav class="nav-links" id="navLinks" aria-label="Main">{links}</nav>
    <a class="btn btn-wa btn-sm" href="{wa_url('Hi, I need help with my vehicle')}" target="_blank" rel="noopener">{icon('wa')}<span>WhatsApp</span></a>
    <button class="menu-btn" id="menuBtn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="navLinks">{icon('menu')}</button>
  </div>
</header>"""


def footer() -> str:
    svc = "".join(f'<a href="/services/{s["slug"]}/">{s["name"]}</a>' for s in LIVE)
    return f"""<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="logo" href="/" style="color:var(--on-deep)"><img src="/assets/img/logo.svg" alt="" width="36" height="36"><span><b>{SITE['name']}</b></span></a>
        <p style="margin-top:12px">Vehicle checks and paperwork help, run by {SITE['operator']}. We are an independent service and are not a government website or part of the Ministry of Road Transport and Highways.</p>
      </div>
      <div><h3>Services</h3>{svc}<a href="{SITE['fastag_url']}" rel="noopener">FASTag services</a><a href="/services/#coming-soon">Coming soon</a></div>
      <div><h3>Company</h3><a href="/about/">About us</a><a href="/contact/">Contact</a><a href="/track-order/">Track an order</a><a href="/sample-report/">Sample report</a></div>
      <div><h3>Policies</h3><a href="/legal/privacy-policy/">Privacy policy</a><a href="/legal/terms/">Terms of use</a><a href="/legal/refund-policy/">Refund policy</a><a href="/legal/disclaimer/">Disclaimer</a><a href="/legal/consent/">Consent notice</a></div>
    </div>
    <div class="foot-legal"><p>&copy; {date.today().year} {SITE['name']}. Vehicle data is shown as returned by authorised data providers and may lag official records. Always confirm with the RTO or the official Parivahan portal before a legal or financial decision.</p></div>
  </div>
</footer>
<a class="fab" href="{wa_url('Hi, I need help with my vehicle')}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{icon('wa')}</a>"""


def page(path: str, title: str, desc: str, body: str, *, noindex: bool = False,
         schema: list | None = None, css: str = "site", chrome: bool = True) -> None:
    url = f"{BASE}/{path}" if path else f"{BASE}/"
    robots = "noindex, nofollow" if noindex or not SITE["launched"] else "index, follow, max-image-preview:large"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in (schema or []))
    cfg = json.dumps({"wa": SITE["wa"], "prices": PRICES})
    full_title = title if SITE["name"] in title else f"{title} | {SITE['name']}"
    html = f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full_title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#0B6E68">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{escape(full_title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary">
<link rel="icon" type="image/svg+xml" href="/assets/img/logo.svg">
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={V}">
{'<link rel="stylesheet" href="/assets/css/admin.css?v={V}">' if css == 'admin' else ''}
{ld}
<script>window.SITE={cfg};</script>
</head>
<body>
{sprite()}
{header() if chrome else ''}
<main id="main">
{body}
</main>
{footer() if chrome else ''}
<script src="/assets/js/site.js?v={V}" defer></script>
</body>
</html>
"""
    if not path:
        target = OUT / "index.html"
    elif path.endswith(".html"):
        target = OUT / path
    else:
        target = OUT / path / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")


# ---------------------------------------------------------------------------
# Reusable blocks
# ---------------------------------------------------------------------------
def check_form(heading: str = "Check any vehicle", default: str = "report", form_id: str = "check") -> str:
    opts = []
    for s in LIVE:
        checked = " checked" if s["key"] == default else ""
        opts.append(
            f'<label class="opt"><input type="radio" name="service" value="{s["service"]}" data-price="{PRICES[s["key"]]}"{checked}>'
            f'<span>{s["name"]}<small>{escape(s["short"])}</small></span><b>&#8377;{PRICES[s["key"]]}</b></label>'
        )
    return f"""<form class="check" id="{form_id}" novalidate>
  <h2>{heading}</h2>
  <p>Enter the registration number. Results come back in minutes on WhatsApp, with a PDF.</p>
  <div class="f">
    <label for="{form_id}-plate">Vehicle number</label>
    <input id="{form_id}-plate" class="plate" name="plate" placeholder="MH 12 AB 1234" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="14" required aria-describedby="{form_id}-err">
    <p class="err" id="{form_id}-err" role="alert">Enter a valid number, like MH12AB1234 or 22BH1234AB.</p>
  </div>
  <fieldset class="f"><legend>What do you need?</legend><div class="opts">{''.join(opts)}</div></fieldset>
  <label class="consent"><input type="checkbox" name="consent" required><span>I am the owner or have the owner's permission, and I agree to the <a href="/legal/consent/">consent notice</a> for this lookup.</span></label>
  <button class="btn btn-brand btn-block" type="submit">{icon('search')}Check now</button>
  <p class="done" role="status" aria-live="polite"></p>
  <p class="safe">{icon('lock')}<span>We never ask for OTPs, bank passwords or card numbers on chat. You pay only through a secure payment link.</span></p>
</form>"""


def faq_block(items: list[tuple[str, str]]) -> tuple[str, dict]:
    html = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in items)
    schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
    return f'<div class="faq">{html}</div>', schema


def page_head(crumb: str, h1: str, lead: str, eyebrow: str = "") -> str:
    eb = f'<span class="eyebrow">{eyebrow}</span>' if eyebrow else ""
    return f"""<section class="page-head"><div class="wrap">
  <p class="crumbs"><a href="/">Home</a> / {crumb}</p>{eb}
  <h1>{h1}</h1><p class="lead">{lead}</p>
</div></section>"""


def cta_band(title: str = "Check a vehicle before you buy, sell or drive it",
             text: str = "Send the number on WhatsApp. A real person replies, usually within minutes.") -> str:
    return f"""<section><div class="wrap"><div class="band">
  <div><h2>{title}</h2><p>{text}</p></div>
  <div class="actions" style="margin:0"><a class="btn btn-wa" href="{wa_url('Hi, I want to check a vehicle')}" target="_blank" rel="noopener">{icon('wa')}WhatsApp us</a><a class="btn btn-ghost" style="color:var(--on-deep);border-color:color-mix(in srgb,var(--on-deep) 30%,transparent)" href="tel:{SITE['tel']}">{icon('phone')}{SITE['phone']}</a></div>
</div></div></section>"""


ORG = {
    "@context": "https://schema.org", "@type": "Organization", "@id": f"{BASE}/#org",
    "name": SITE["name"], "url": f"{BASE}/", "logo": f"{BASE}/assets/img/logo.svg",
    "contactPoint": [{"@type": "ContactPoint", "telephone": SITE["tel"], "contactType": "customer service",
                      "areaServed": "IN", "availableLanguage": ["English", "Hindi"]}],
}


def crumbs_ld(*pairs: tuple[str, str]) -> dict:
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"}]
    for i, (name, path) in enumerate(pairs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": name, "item": f"{BASE}/{path}"})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
HOME_FAQ = [
    ("What does an RC check show?", "Registration date, vehicle class, make and model, fuel type, colour, chassis and engine number (partly masked), the registering RTO, hypothecation (loan) status, and whether the RC is active, suspended or blacklisted. The owner's name is masked for privacy."),
    ("How do you check challans?", "We look up the vehicle number against e-challan records and list each challan with its date, offence, place, amount and whether it is pending or paid. We cannot cancel or reduce a challan, but we explain your options, such as paying online or contesting it at a Lok Adalat."),
    ("Is this an official government website?", "No. We are an independent service. The official sources are the Parivahan and e-Challan portals run by the Ministry of Road Transport and Highways. We get data through authorised providers and present it in a clear report."),
    ("Can I check someone else's vehicle?", "Only with the owner's permission, or for a legitimate reason such as buying a used vehicle from them. You confirm this every time you ask for a check."),
    ("How fast will I get the report?", "Usually within a few minutes of payment, between 8 am and 9 pm. If a data source is down, we tell you and either retry or refund you in full."),
    ("What if the report fails or the number is wrong?", "If we cannot fetch data for a correct number, you get a full refund. If the number was typed wrong, we run it again for free once."),
    ("Do you still do FASTag?", "Yes. New FASTag, recharge, KYC and blacklist fixes continue on our FASTag site, fasttagservice.in."),
]


def build_home() -> None:
    cards = "".join(
        f'<a class="card" href="/services/{s["slug"]}/"><span class="tag live">Live</span><span class="ic">{icon(s["icon"])}</span>'
        f'<h3>{s["name"]}</h3><p>{escape(s["short"])}</p><span class="price">&#8377;{PRICES[s["key"]]}</span></a>'
        for s in LIVE
    )
    cards += (f'<a class="card" href="{SITE["fastag_url"]}" rel="noopener"><span class="tag live">Live</span><span class="ic">{icon("tag")}</span>'
              '<h3>FASTag</h3><p>New tag, recharge, KYC and blacklist fixes for every NETC bank.</p><span class="more">Go to FASTag site ' + icon("arrow") + '</span></a>')
    soon = "".join(f'<div class="card soon"><span class="tag">Soon</span><span class="ic">{icon(i)}</span><h3>{n}</h3><p>{d}</p></div>' for i, n, d in SOON[:4])
    faq_html, faq_ld = faq_block(HOME_FAQ)
    body = f"""<section class="hero"><div class="wrap hero-grid">
  <div>
    <span class="eyebrow">RC · Challan · FASTag · Vehicle reports</span>
    <h1>Every vehicle check, in one place.</h1>
    <p class="lead">Check RC details and pending challans for any Indian vehicle before you buy, sell or drive it. Enter the number, pay a small fee, and get a clear report on WhatsApp in minutes.</p>
    <div class="actions">
      <a class="btn btn-brand" href="#check">{icon('search')}Check a vehicle</a>
      <a class="btn btn-ghost" href="/sample-report/">{icon('report')}See a sample report</a>
    </div>
    <ul class="chips">
      <li>{icon('check')}All states and UTs</li>
      <li>{icon('check')}Report in minutes</li>
      <li>{icon('check')}Refund if a check fails</li>
    </ul>
  </div>
  {check_form()}
</div></section>

<section id="services"><div class="wrap">
  <h2>Services available today</h2>
  <p class="lead">Start with the check you need. The full report bundles everything and costs less than buying each one.</p>
  <div class="grid g4">{cards}</div>
</div></section>

<section class="alt"><div class="wrap">
  <h2>How it works</h2>
  <div class="grid g4">
    <ol class="steps" style="display:contents">
      <li><h3>Enter the number</h3><p>Type the registration number and pick RC, challan or the full report.</p></li>
      <li><h3>Give consent</h3><p>Confirm you own the vehicle or have the owner's permission.</p></li>
      <li><h3>Pay securely</h3><p>We send a payment link. UPI, cards and net banking all work.</p></li>
      <li><h3>Get the report</h3><p>A clear summary on WhatsApp and a PDF you can keep or share.</p></li>
    </ol>
  </div>
</div></section>

<section><div class="wrap">
  <h2>Why people check a vehicle first</h2>
  <div class="grid g3">
    <div class="card"><span class="ic">{icon('rc')}</span><h3>Buying a used car or bike</h3><p>Match the RC to the seller, see if a bank loan is still open, and spot a blacklisted RC before you pay.</p></div>
    <div class="card"><span class="ic">{icon('challan')}</span><h3>Clearing old challans</h3><p>Pending challans block RC transfer and NOC. Find them early and pay or contest them in time.</p></div>
    <div class="card"><span class="ic">{icon('shield')}</span><h3>Staying road-legal</h3><p>Know when insurance, PUC and fitness run out, so a checkpoint never surprises you.</p></div>
  </div>
</div></section>

<section class="alt" id="coming-soon"><div class="wrap">
  <h2>Coming soon</h2>
  <p class="lead">More checks and RTO paperwork help are on the way. Ask on WhatsApp and we'll tell you when each one goes live.</p>
  <div class="grid g4">{soon}</div>
  <p style="margin-top:20px"><a href="/services/#coming-soon">See everything we're adding {icon('arrow')}</a></p>
</div></section>

<section><div class="wrap">
  <h2 class="center">Questions</h2>
  {faq_html}
</div></section>
{cta_band()}"""
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "@id": f"{BASE}/#website", "name": SITE["name"], "url": f"{BASE}/", "publisher": {"@id": f"{BASE}/#org"}}
    offers = {"@context": "https://schema.org", "@type": "OfferCatalog", "name": "Vehicle checks", "itemListElement": [
        {"@type": "Offer", "price": PRICES[s["key"]], "priceCurrency": "INR", "itemOffered": {"@type": "Service", "name": s["name"]}} for s in LIVE]}
    page("", f"RC and Challan Check for Any Vehicle | {SITE['name']}",
         "Check RC details and pending e-challans for any Indian vehicle. Enter the number, pay a small fee and get a clear report on WhatsApp in minutes.",
         body, schema=[ORG, site_ld, offers, faq_ld])


SERVICE_PAGES = {
    "rc-check": {
        "h1": "RC check by vehicle number",
        "lead": "See the registration details of any Indian vehicle before you buy it, sell it or lend it. One check, one clear report.",
        "title": "RC Check by Vehicle Number, Owner and Status",
        "desc": f"Check RC status, registration date, make, model, fuel, RTO and loan status for any vehicle number in India. Report on WhatsApp in minutes for Rs {PRICES['rc']}.",
        "shows": ["RC status: active, suspended, cancelled or blacklisted", "Registration date and registering RTO", "Make, model, variant, colour and fuel type",
                  "Vehicle class and seating capacity", "Chassis and engine number (partly masked)", "Owner name (masked) and number of owners",
                  "Hypothecation: whether a bank loan is still recorded", "Insurance, PUC and fitness expiry, where the source provides them"],
        "use": [("Buying used", "Match the RC to the seller's papers and look for an open loan before paying."),
                ("Selling", "Show a buyer a clean, up-to-date report to close the sale faster."),
                ("Fleet owners", "Check many vehicles at once. Ask about business pricing on WhatsApp.")],
        "faq": [("Will I see the owner's full name and address?", "No. To protect privacy the owner's name is partly masked and the address is not shown. If you are the owner, your own RC copy has the full details."),
                ("What does a blacklisted RC mean?", "The RTO or police has flagged the vehicle, for example for unpaid tax, a court order or a theft report. A blacklisted vehicle cannot be transferred until the flag is removed."),
                ("How current is the data?", "As current as the transport department's records, which can lag a few days behind recent changes such as a new transfer or loan closure.")],
    },
    "challan-check": {
        "h1": "Challan check by vehicle number",
        "lead": "Find every pending and paid e-challan on a vehicle, with the offence, date, place and amount, in one list.",
        "title": "E-Challan Check by Vehicle Number, Pending and Paid",
        "desc": f"Check pending and paid traffic e-challans on any vehicle number in India, with offence, date, place and amount. Report on WhatsApp for Rs {PRICES['challan']}.",
        "shows": ["Every challan found on the vehicle number", "Status: pending, paid, or sent to court", "Date, time and place of the offence",
                  "Offence description and section of the Motor Vehicles Act", "Fine amount for each challan and the total due", "Issuing state and authority"],
        "use": [("Before a transfer", "Pending challans can block RC transfer and NOC. Clear them first."),
                ("Buying used", "Make sure the seller clears old fines before you take over the vehicle."),
                ("Your own vehicle", "Catch camera challans you were never told about, before late penalties.")],
        "faq": [("Can you cancel or reduce my challan?", "No. Only the issuing authority or a court can do that. We explain your options, such as paying online or contesting it at a National Lok Adalat sitting."),
                ("Do you show challans from all states?", "We show what the national e-challan records hold. A few city systems keep separate records, and we tell you when a state isn't covered."),
                ("Can I pay the challan through you?", "Not yet. We send you the official payment link for each challan. Paying directly keeps your receipt in your name.")],
    },
    "vehicle-report": {
        "h1": "Full vehicle report",
        "lead": "RC details, every challan, and the insurance, PUC and fitness dates of a vehicle, in one PDF. Best value if you're buying used.",
        "title": "Full Vehicle Report: RC, Challan, Insurance and PUC",
        "desc": f"One report with RC details, pending challans and insurance, PUC and fitness validity for any Indian vehicle. Delivered as a PDF on WhatsApp for Rs {PRICES['report']}.",
        "shows": ["Everything in the RC check", "Everything in the challan check", "Insurance status and expiry, where available",
                  "PUC and fitness certificate validity, where available", "A one-line verdict: clear, needs attention, or do not buy yet", "A shareable PDF with a report ID you can verify with us"],
        "use": [("Used car or bike", "The one check to run before handing over money."),
                ("Second-hand dealers", "Attach a report to every listing to build buyer trust."),
                ("Insurance and loans", "Give an insurer or lender a single document with the vehicle's history.")],
        "faq": [("Why is the full report cheaper than RC and challan separately?", f"Separately they cost Rs {PRICES['rc'] + PRICES['challan']}. Bundled, we fetch both in one go and pass the saving on: Rs {PRICES['report']}."),
                ("Is insurance status always included?", "Only when the data source has it. If a field is unavailable we mark it clearly rather than guess."),
                ("Can I check more than one vehicle?", "Yes. Send each number on WhatsApp. For ten or more a month, ask about business pricing.")],
    },
}


def build_services() -> None:
    for s in LIVE:
        p = SERVICE_PAGES[s["slug"]]
        shows = "".join(f"<li>{icon('check')}<span>{escape(x)}</span></li>" for x in p["shows"])
        uses = "".join(f'<div class="card"><h3>{escape(t)}</h3><p>{escape(d)}</p></div>' for t, d in p["use"])
        faq_html, faq_ld = faq_block(p["faq"])
        body = f"""{page_head(f'<a href="/services/">Services</a> / {s["name"]}', p['h1'], p['lead'], f'&#8377;{PRICES[s["key"]]} per vehicle')}
<section><div class="wrap split">
  <div class="prose">
    <h2>What the report shows</h2>
    <ul class="ticks">{shows}</ul>
    <h2>Who uses it</h2>
    <div class="grid g3" style="margin-top:12px">{uses}</div>
    <h2>Questions</h2>
    {faq_html}
    <div class="note">{icon('info')}<p>We are an independent service, not a government website. Data comes from authorised providers and can lag official records. For a legal decision, confirm on the official Parivahan portal or at the RTO.</p></div>
  </div>
  {check_form(f"Get your {s['form']}", default=s['key'])}
</div></section>
{cta_band()}"""
        svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "provider": {"@id": f"{BASE}/#org"},
                  "areaServed": {"@type": "Country", "name": "India"},
                  "offers": {"@type": "Offer", "price": PRICES[s["key"]], "priceCurrency": "INR"}}
        page(f"services/{s['slug']}/", p["title"], p["desc"], body,
             schema=[svc_ld, faq_ld, crumbs_ld(("Services", "services/"), (s["name"], f"services/{s['slug']}/"))])

    live = "".join(
        f'<a class="card" href="/services/{s["slug"]}/"><span class="tag live">Live</span><span class="ic">{icon(s["icon"])}</span><h3>{s["name"]}</h3><p>{escape(s["short"])}</p><span class="price">&#8377;{PRICES[s["key"]]}</span></a>'
        for s in LIVE)
    live += f'<a class="card" href="{SITE["fastag_url"]}" rel="noopener"><span class="tag live">Live</span><span class="ic">{icon("tag")}</span><h3>FASTag</h3><p>New tag, recharge, KYC, replacement and the NHAI annual pass.</p><span class="more">fasttagservice.in {icon("arrow")}</span></a>'

    def soon_cards(rows, label):
        return "".join(
            f'<div class="card soon"><span class="tag">{label}</span><span class="ic">{icon(i)}</span><h3>{n}</h3><p>{d}</p>'
            f'<a class="more" href="{wa_url("Hi, please tell me when " + n + " is available")}" target="_blank" rel="noopener">Notify me {icon("arrow")}</a></div>'
            for i, n, d in rows)

    body = f"""{page_head('Services', 'Vehicle services', 'Checks you can buy today, and the paperwork help we are adding next.')}
<section><div class="wrap">
  <h2>Available now</h2>
  <div class="grid g4">{live}</div>
</div></section>
<section class="alt" id="coming-soon"><div class="wrap">
  <h2>Compliance checks, coming soon</h2>
  <p class="lead">Know exactly when each document runs out.</p>
  <div class="grid g3">{soon_cards(SOON, 'Soon')}</div>
</div></section>
<section><div class="wrap">
  <h2>RTO paperwork help, coming soon</h2>
  <p class="lead">We prepare the documents and guide you through each RTO step. Government fees are paid by you, directly to the department.</p>
  <div class="grid g3">{soon_cards(ASSIST, 'Soon')}</div>
  <div class="note">{icon('info')}<p>Assistance services help you complete government procedures yourself. We do not issue RCs, licences or NOCs, and we cannot speed up an RTO's decision.</p></div>
</div></section>
{cta_band()}"""
    page("services/", "Vehicle Services: RC, Challan, FASTag and More",
         "RC check, challan check and full vehicle reports today, with insurance, PUC, fitness, road tax and RTO paperwork help coming soon.",
         body, schema=[crumbs_ld(("Services", "services/"))])


def build_pricing() -> None:
    rows = "".join(
        f'<tr><td><b>{s["name"]}</b><br><span style="color:var(--soft);font-size:.88rem">{escape(s["short"])}</span></td><td class="num"><b>&#8377;{PRICES[s["key"]]}</b></td><td><a href="/services/{s["slug"]}/">Details</a></td></tr>'
        for s in LIVE)
    rows += f'<tr><td><b>FASTag services</b><br><span style="color:var(--soft);font-size:.88rem">New tag, recharge, KYC, replacement</span></td><td class="num">See FASTag site</td><td><a href="{SITE["fastag_url"]}pricing" rel="noopener">Charges</a></td></tr>'
    faq_html, faq_ld = faq_block([
        ("Are prices inclusive of GST?", "Yes. The price you see is the price you pay. Your receipt shows the GST portion."),
        ("When do I pay?", "After you send the vehicle number we reply with a secure payment link. The check runs only after payment is confirmed."),
        ("What if the check fails?", "If we cannot fetch data for a correctly typed number, we refund the full amount to the original payment method, usually within 5 to 7 working days."),
        ("Do you offer business pricing?", "Yes, for dealers, fleets, insurers and lenders who run ten or more checks a month. Message us on WhatsApp with your expected volume."),
    ])
    body = f"""{page_head('Pricing', 'Simple pricing', 'One price per vehicle, GST included. No subscription and no hidden charges.')}
<section><div class="wrap">
  <div class="table-wrap"><table>
    <thead><tr><th>Service</th><th class="num">Price per vehicle</th><th></th></tr></thead>
    <tbody>{rows}</tbody>
  </table></div>
  <div class="note">{icon('info')}<p>Challan fines, government fees and insurance premiums are not included. You pay those directly to the authority or insurer.</p></div>
  <h2 style="margin-top:48px" class="center">Payment questions</h2>
  {faq_html}
</div></section>
{cta_band()}"""
    page("pricing/", "Pricing for RC and Challan Checks",
         f"RC check Rs {PRICES['rc']}, challan check Rs {PRICES['challan']}, full vehicle report Rs {PRICES['report']}. GST included, full refund if a check fails.",
         body, schema=[faq_ld, crumbs_ld(("Pricing", "pricing/"))])


def build_sample() -> None:
    kv = [("Registration date", "12 Mar 2019"), ("Registering RTO", "MH-12, Pune"), ("Owner", "R***** K*****"), ("Owner count", "2nd owner"),
          ("Maker / model", "Maruti Suzuki Swift VXI"), ("Fuel", "Petrol"), ("Colour", "Pearl White"), ("Vehicle class", "Motor Car (LMV)"),
          ("Chassis no.", "MA3******8821"), ("Engine no.", "K12M****4410"), ("Financer", "None recorded"), ("Insurance valid till", "04 Feb 2027"),
          ("PUC valid till", "18 Oct 2026"), ("Fitness valid till", "11 Mar 2034")]
    kv_html = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in kv)
    challans = [("14 Aug 2026", "Over-speeding (camera)", "Pune, Mumbai-Bengaluru Hwy", "1,000", "warn", "Pending"),
                ("02 Jan 2026", "No helmet / seat belt", "Pimpri-Chinchwad", "1,000", "ok", "Paid"),
                ("21 Jun 2025", "Signal jump", "Pune, FC Road", "500", "ok", "Paid")]
    ch_rows = "".join(f'<tr><td>{d}</td><td>{o}</td><td>{p}</td><td class="num">&#8377;{a}</td><td><span class="pill {c}">{s}</span></td></tr>' for d, o, p, a, c, s in challans)
    body = f"""{page_head('Sample report', 'What your report looks like', 'This is an example with made-up details, so you know what you get before you pay.')}
<section><div class="wrap">
  <div class="report">
    <div class="watermark" aria-hidden="true">SAMPLE</div>
    <div class="report-head">
      <div><p style="color:inherit;opacity:.75;font-size:.85rem">Full vehicle report · Report ID VD-SAMPLE-0001</p><h2 style="color:inherit;font-size:1.3rem">Maruti Suzuki Swift VXI</h2></div>
      <span class="plate-sm">MH 12 XX 0000</span>
    </div>
    <div class="report-body">
      <p><span class="pill warn">Needs attention</span> &nbsp;RC is active with no loan recorded. One challan of &#8377;1,000 is pending.</p>
      <h3 style="margin:24px 0 8px">Registration</h3>
      <dl class="kv">{kv_html}<div><dt>RC status</dt><dd><span class="pill ok">Active</span></dd></div><div><dt>Blacklist</dt><dd><span class="pill ok">Not blacklisted</span></dd></div></dl>
      <h3 style="margin:28px 0 8px">Challans</h3>
      <div class="table-wrap" style="margin-top:8px"><table>
        <thead><tr><th>Date</th><th>Offence</th><th>Place</th><th class="num">Amount</th><th>Status</th></tr></thead>
        <tbody>{ch_rows}</tbody>
      </table></div>
      <p style="margin-top:20px;font-size:.84rem">Generated {date.today().strftime('%d %b %Y')}. Data as returned by authorised providers from transport department records. Confirm on the official Parivahan portal before a legal or financial decision.</p>
    </div>
  </div>
  <div class="actions" style="justify-content:center;margin-top:32px"><a class="btn btn-brand" href="/#check">{icon('search')}Get a real report</a></div>
</div></section>"""
    page("sample-report/", "Sample Vehicle Report: RC and Challan",
         "See an example vehicle report with RC details, loan status, insurance and PUC dates, and a challan list, before you buy a check.",
         body, schema=[crumbs_ld(("Sample report", "sample-report/"))])


def build_simple_pages() -> None:
    # About
    body = f"""{page_head('About', f'About {SITE["name"]}', 'Vehicle checks and paperwork help from the team behind FASTag Service.')}
<section><div class="wrap prose">
  <p>{SITE['name']} is run by {SITE['operator']}, which has helped vehicle owners across India with FASTag issuance, recharge and KYC. Customers kept asking us the same questions: does this car have pending challans, is the RC clean, is there still a loan on it. {SITE['name']} answers those questions in one place.</p>
  <h2>What we believe</h2>
  <ul class="ticks">
    <li>{icon('check')}<span><b>Clear, not clever.</b> Every report states plainly what is fine and what needs attention.</span></li>
    <li>{icon('check')}<span><b>Privacy first.</b> We mask owner details, ask for consent on every check, and delete report data on a fixed schedule.</span></li>
    <li>{icon('check')}<span><b>Fair money.</b> One price, GST included, and a full refund when a check fails.</span></li>
    <li>{icon('check')}<span><b>Real people.</b> A person answers on WhatsApp and phone, {SITE['hours']}.</span></li>
  </ul>
  <h2>Where our data comes from</h2>
  <p>We use licensed data providers that hold access arrangements for transport department records. We do not scrape government websites. We are not a government body and not affiliated with the Ministry of Road Transport and Highways, NIC or any RTO.</p>
</div></section>
{cta_band()}"""
    page("about/", "About Us", f"{SITE['name']} offers RC checks, challan checks and vehicle reports, run by the team behind FASTag Service.", body,
         schema=[ORG, crumbs_ld(("About", "about/"))])

    # Contact
    body = f"""{page_head('Contact', 'Talk to a real person', f'WhatsApp is fastest. We reply {SITE["hours"]}.')}
<section><div class="wrap">
  <div class="grid g3" style="margin-top:0">
    <a class="card" href="{wa_url('Hi, I need help')}" target="_blank" rel="noopener"><span class="ic">{icon('wa')}</span><h3>WhatsApp</h3><p>Send a vehicle number or a question. Usually answered in minutes.</p><span class="more">Open chat {icon('arrow')}</span></a>
    <a class="card" href="tel:{SITE['tel']}"><span class="ic">{icon('phone')}</span><h3>Phone</h3><p>{SITE['phone']}</p><span class="more">Call now {icon('arrow')}</span></a>
    <a class="card" href="mailto:{SITE['email']}"><span class="ic">{icon('mail')}</span><h3>Email</h3><p>{SITE['email']}<br>For refunds, invoices and business pricing.</p><span class="more">Write to us {icon('arrow')}</span></a>
  </div>
  <div class="note">{icon('shield')}<p>We will never ask for an OTP, UPI PIN, bank password or card number on chat or phone. If anyone claiming to be us does, do not share it.</p></div>
</div></section>"""
    page("contact/", "Contact Us", f"Reach {SITE['name']} on WhatsApp, phone or email for RC checks, challan checks, refunds and business pricing.", body,
         schema=[ORG, crumbs_ld(("Contact", "contact/"))])

    # Track order
    body = f"""{page_head('Track an order', 'Track your order', 'Online order tracking is coming with customer accounts. Until then, send your order or report ID on WhatsApp.')}
<section><div class="wrap" style="max-width:560px">
  <form class="check" id="track" novalidate>
    <h2>Find my order</h2>
    <div class="f"><label for="oid">Order or report ID</label><input id="oid" class="plate" style="background:var(--surface);color:var(--ink);border-color:var(--line)" placeholder="VD-2026-000123" autocomplete="off"></div>
    <a class="btn btn-wa btn-block" id="trackBtn" href="{wa_url('Hi, please share the status of my order')}" target="_blank" rel="noopener">{icon('wa')}Ask on WhatsApp</a>
    <p class="safe">{icon('info')}<span>Your order ID is in the payment confirmation message.</span></p>
  </form>
</div></section>
<script>document.getElementById('oid').addEventListener('input',function(e){{var v=e.target.value.trim();document.getElementById('trackBtn').href='https://wa.me/{SITE['wa']}?text='+encodeURIComponent('Hi, please share the status of my order'+(v?' '+v:''));}});</script>"""
    page("track-order/", "Track an Order", "Check the status of your RC check, challan check or vehicle report order.", body, noindex=True)


LEGAL = {
    "privacy-policy": ("Privacy policy", "How we collect, use, protect and delete personal data, under India's Digital Personal Data Protection Act, 2023.", [
        ("Who we are", [f"{SITE['name']} is operated by {SITE['operator']} (the data fiduciary for this service). Contact: {SITE['email']}, {SITE['phone']}."]),
        ("What we collect", ["Your mobile number and name, when you contact us or place an order.", "The vehicle registration number you ask us to check.",
                             "Payment reference and status from our payment gateway. We never see or store card numbers, UPI PINs or bank passwords.",
                             "The vehicle report returned by our data provider.", "Basic technical data such as browser type, for security and site analytics."]),
        ("Why we use it", ["To run the check you asked for and deliver the report.", "To process payments, refunds and invoices.",
                           "To meet legal, tax and audit duties.", "To prevent misuse, such as bulk checks on vehicles a person has no right to check."]),
        ("Consent", ["We ask for your consent before every lookup. You can withdraw consent at any time by writing to us; this does not affect checks already completed."]),
        ("Who we share it with", ["Licensed vehicle data providers, only the registration number needed to fetch the record.", "Our payment gateway, to process payment.",
                                  "Government authorities, when required by law.", "We do not sell personal data and we do not share it for advertising."]),
        ("How long we keep it", ["Vehicle reports: 90 days, then deleted. Order and payment records: as long as tax law requires (currently up to 8 years).",
                                 "Chat history: 12 months, unless needed for an open complaint."]),
        ("Your rights", ["Ask for a summary of the personal data we hold about you.", "Ask us to correct or erase it, subject to legal retention.",
                         "Withdraw consent.", "Nominate someone to exercise your rights.", f"Raise a grievance with our Grievance Officer at {SITE['email']}. We respond within 7 days. If unsatisfied, you may approach the Data Protection Board of India."]),
        ("Security", ["Data is encrypted in transit and at rest. Access is limited to staff who need it, protected by two-factor login, and logged."]),
    ]),
    "terms": ("Terms of use", "The terms that apply when you use this website or buy a vehicle check.", [
        ("The service", [f"{SITE['name']} provides vehicle information reports using data from licensed providers, and help with vehicle paperwork. We are not a government body."]),
        ("Your responsibilities", ["Request checks only for vehicles you own, or with the owner's permission, or for a lawful purpose such as buying that vehicle.",
                                   "Do not use reports to harass, stalk or discriminate against anyone.", "Do not resell or republish reports without our written permission.",
                                   "Give a correct vehicle number. A free re-run is offered once for a typo."]),
        ("Accuracy", ["Reports reflect source records at the time of the check, which may be incomplete or out of date. Confirm critical facts on the official Parivahan portal or with the RTO before a legal or financial decision."]),
        ("Liability", ["Our total liability for any order is limited to the amount you paid for it. We are not liable for decisions made on the basis of a report."]),
        ("Suspension", ["We may refuse or stop service where we suspect misuse, such as bulk checks without a lawful reason."]),
        ("Law and disputes", ["These terms are governed by the laws of India. Courts in Pune, Maharashtra have jurisdiction."]),
    ]),
    "refund-policy": ("Refund and cancellation policy", "When you get your money back for a vehicle check, and how long it takes.", [
        ("Full refund", ["If we cannot fetch data for a correctly typed registration number.", "If you were charged twice for the same order.", "If you cancel before the check has started."]),
        ("Free re-run instead of refund", ["If the number you gave was typed wrong, we run the correct number once at no charge."]),
        ("No refund", ["Once a report has been delivered for the number you gave, including when the source has no challans or limited fields for that vehicle."]),
        ("How refunds are paid", ["To the original payment method, started within 2 working days of approval. Your bank usually credits it within 5 to 7 working days."]),
        ("How to ask", [f"WhatsApp or email {SITE['email']} with your order ID."]),
    ]),
    "disclaimer": ("Disclaimer", "Important limits on what our reports and assistance services are.", [
        ("Not a government website", [f"{SITE['name']} is an independent private service. It is not affiliated with, endorsed by or part of the Ministry of Road Transport and Highways, the National Informatics Centre, any State Transport Department or any RTO. The official portals are parivahan.gov.in and echallan.parivahan.gov.in."]),
        ("Data source", ["Reports use data supplied by licensed third-party providers. We present it as received, and mark any field that is unavailable."]),
        ("No legal advice", ["Explanations of challans, transfers and RTO steps are general information, not legal advice."]),
        ("Assistance services", ["Where we help with RTO procedures, the decision rests with the authority. Government fees are separate and paid by you."]),
    ]),
    "consent": ("Consent notice", "What you agree to when you ask us to check a vehicle.", [
        ("What we will do", ["Send the registration number you entered to a licensed data provider to fetch the vehicle's registration and challan records.",
                             "Show you the result in a report, with the owner's name masked and no address.", "Keep the report for 90 days so you can download it again, then delete it."]),
        ("What you confirm", ["You own the vehicle, or have the owner's permission, or have a lawful reason to check it (for example, you are buying it).",
                              "You will use the report only for that purpose."]),
        ("Your choices", [f"You can withdraw consent or ask us to delete your report early by writing to {SITE['email']}. See our privacy policy for all your rights."]),
    ]),
}


def build_legal() -> None:
    for slug, (h1, lead, sections) in LEGAL.items():
        parts = []
        for heading, paras in sections:
            if len(paras) == 1:
                parts.append(f"<h2>{escape(heading)}</h2><p>{escape(paras[0])}</p>")
            else:
                parts.append(f"<h2>{escape(heading)}</h2><ul>{''.join(f'<li>{escape(p)}</li>' for p in paras)}</ul>")
        body = f"""{page_head(h1, h1, lead)}
<section><div class="wrap prose">
  <p style="font-size:.88rem;color:var(--soft)">Last updated {date.today().strftime('%d %B %Y')}. Draft for review by a lawyer before launch.</p>
  {''.join(parts)}
</div></section>"""
        page(f"legal/{slug}/", h1, lead, body, schema=[crumbs_ld((h1, f"legal/{slug}/"))])


def build_404() -> None:
    body = f"""<section class="hero"><div class="wrap center" style="max-width:640px">
  <span class="eyebrow">Error 404</span><h1>This page took a wrong turn.</h1>
  <p class="lead">The link may be old or mistyped. Try one of these instead.</p>
  <div class="actions" style="justify-content:center"><a class="btn btn-brand" href="/">Go home</a><a class="btn btn-ghost" href="/services/">All services</a></div>
</div></section>"""
    page("404.html", "Page Not Found", "The page you were looking for could not be found.", body, noindex=True)


# ---------------------------------------------------------------------------
# Admin prototype (static, illustrative data, not indexed, not connected)
# ---------------------------------------------------------------------------
def build_admin() -> None:
    kpis = [("Orders this month", "—", "Live once the backend is connected"), ("Revenue", "—", "Customer payments, GST incl."),
            ("Provider cost", "—", "Target under Rs 3 per combined check"), ("Success rate", "—", "Delivered / paid orders")]
    kpi_html = "".join(f'<div class="kpi"><p>{a}</p><strong>{b}</strong><small>{c}</small></div>' for a, b, c in kpis)
    providers = [("API Sathi", "Primary", "₹3.00", "₹3.12", "Testing"), ("Eko", "Fallback", "₹3.00", "₹2.04", "Testing"),
                 ("VerifyAll", "Candidate", "—", "—", "Awaiting quote")]
    prov_rows = "".join(f'<tr><td><b>{n}</b></td><td>{r}</td><td class="num">{a}</td><td class="num">{b}</td><td><span class="pill warn">{s}</span></td>'
                        f'<td><label class="switch"><input type="checkbox" {"checked" if r != "Candidate" else ""} disabled><span></span></label></td></tr>' for n, r, a, b, s in providers)
    price_rows = "".join(f'<tr><td>{s["name"]}</td><td class="num"><input class="mini" type="number" value="{PRICES[s["key"]]}" disabled aria-label="{s["name"]} price"></td></tr>' for s in LIVE)
    orders = [("VD-2026-000123", "MH 12 XX 0001", "Full report", "₹79", "ok", "Delivered"),
              ("VD-2026-000122", "DL 3C XX 0002", "Challan", "₹49", "warn", "Retrying"),
              ("VD-2026-000121", "KA 01 XX 0003", "RC", "₹49", "bad", "Refund due")]
    order_rows = "".join(f'<tr><td class="mono">{a}</td><td class="mono">{b}</td><td>{c}</td><td class="num">{d}</td><td><span class="pill {e}">{f}</span></td></tr>' for a, b, c, d, e, f in orders)
    side = "".join(f'<a href="#{h.lower()}"{" aria-current=page" if i == 0 else ""}>{h}</a>' for i, h in enumerate(["Overview", "Orders", "Providers", "Pricing", "Refunds", "Customers", "Audit log"]))
    body = f"""<div class="admin">
  <aside class="admin-side"><a class="logo" href="/" style="color:inherit"><img src="/assets/img/logo.svg" alt="" width="32" height="32"><span><b>{SITE['name']}</b><small>ADMIN</small></span></a><nav>{side}</nav></aside>
  <div class="admin-main">
    <div class="proto">{icon('info')}<p><b>Prototype.</b> This screen shows the planned admin layout. It is not connected to any data; the rows below are placeholders.</p></div>
    <h1 id="overview">Overview</h1>
    <div class="kpis">{kpi_html}</div>
    <div class="panels">
      <section class="panel" id="orders"><h2>Recent orders</h2><div class="table-wrap"><table><thead><tr><th>Order</th><th>Vehicle</th><th>Service</th><th class="num">Amount</th><th>Status</th></tr></thead><tbody>{order_rows}</tbody></table></div></section>
      <section class="panel" id="pricing"><h2>Customer prices</h2><div class="table-wrap"><table><thead><tr><th>Service</th><th class="num">Price (₹)</th></tr></thead><tbody>{price_rows}</tbody></table></div><p class="hint">Provider cost is stored separately from selling price, per order.</p></section>
    </div>
    <section class="panel" id="providers"><h2>Data providers</h2><p class="hint">Published list prices before GST, as researched. Replace with written production quotes.</p><div class="table-wrap"><table><thead><tr><th>Provider</th><th>Role</th><th class="num">RC</th><th class="num">Challan</th><th>Status</th><th>Enabled</th></tr></thead><tbody>{prov_rows}</tbody></table></div></section>
  </div>
</div>"""
    page("admin/", "Admin (prototype)", "Admin dashboard prototype.", body, noindex=True, css="admin", chrome=False)


# ---------------------------------------------------------------------------
# Static files
# ---------------------------------------------------------------------------
INDEXABLE = ["", "services/", *[f"services/{s['slug']}/" for s in LIVE], "pricing/", "sample-report/", "about/", "contact/",
             *[f"legal/{k}/" for k in LEGAL]]


def build_static() -> None:
    urls = "".join(f"<url><loc>{BASE}/{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in INDEXABLE)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    if SITE["launched"]:
        robots = f"User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /track-order/\n\nSitemap: {BASE}/sitemap.xml\n"
        prelaunch = ""
    else:
        robots = "User-agent: *\nDisallow: /\n"
        prelaunch = "  X-Robots-Tag: noindex, nofollow\n"
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")
    (OUT / "_headers").write_text("""/*
""" + prelaunch + """  X-Frame-Options: SAMEORIGIN
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Strict-Transport-Security: max-age=31536000
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Cache-Control: public, max-age=0, must-revalidate

/admin/*
  X-Robots-Tag: noindex, nofollow

/assets/fonts/*
  Cache-Control: public, max-age=31536000, immutable
""", encoding="utf-8")


def main() -> None:
    build_home()
    build_services()
    build_pricing()
    build_sample()
    build_simple_pages()
    build_legal()
    build_404()
    build_admin()
    build_static()
    count = sum(1 for _ in OUT.rglob("*.html"))
    print(f"Built {count} pages for {BASE}")


if __name__ == "__main__":
    main()
