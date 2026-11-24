#!/usr/bin/env python3
"""Generate the /services/ and /tools/ hub pages.

Both folders had leaf pages but no index, so /services/ and /tools/ returned the
404 page on Pages. The nav and footer are lifted verbatim from /banks/index.html
so the three hubs cannot drift apart; only the head and the body sections here
are hub-specific.
"""
import pathlib, re, html, json

SRC = pathlib.Path("banks/index.html").read_text()
NAV = SRC[SRC.index("<body>") + len("<body>"):SRC.index('<header class="subhero">')]
FOOT = SRC[SRC.index('<footer class="footer">'):]
GA = SRC[SRC.index("    <!-- Google Analytics 4 -->"):SRC.index("</head>")]

WA = "https://wa.me/919452181700?text="


def icon(name):
    return f'<svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#{name}"/></svg>'


def card(ic, title, blurb, href, cta):
    return (f'            <div class="rcard"><div class="ic">{icon(ic)}</div><h3>{html.escape(title)}</h3>'
            f'<p>{html.escape(blurb)}</p><a href="{href}">{html.escape(cta)} {icon("i-arrow-right")}</a></div>')


def faq_html(qa):
    return "\n".join(
        '                <div class="faq-item">\n'
        f'                    <button class="faq-q" type="button">{html.escape(q)}{icon("i-chevron-down")}</button>\n'
        f'                    <div class="faq-a"><p>{html.escape(a)}</p></div>\n'
        '                </div>' for q, a in qa)


def page(*, path, crumb, title, desc, h1, lead, ic, intro_html, eyebrow, grid_title,
         cards, after_grid, faq_title, qa, og="og-image.png"):
    url = "https://fasttagservice.in" + path
    t, d = html.escape(title), html.escape(desc)
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://fasttagservice.in/"},
        {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    items = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": c[1], "url": "https://fasttagservice.in" + c[3]}
        for i, c in enumerate(cards)]}
    og_url = f"https://fasttagservice.in/assets/{'og/' if og != 'og-image.png' else 'images/'}{og}"
    head = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <script>document.documentElement.className+=" js";</script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{t}</title>
    <meta name="description" content="{d}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <meta name="theme-color" content="#10202B">
    <link rel="canonical" href="{url}">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{t}">
    <meta property="og:description" content="{d}">
    <meta property="og:image" content="{og_url}">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:url" content="{url}">
    <meta property="og:site_name" content="FASTag Service">
    <meta property="og:locale" content="en_IN">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{t}">
    <meta name="twitter:description" content="{d}">
    <meta name="twitter:image" content="{og_url}">
    <link rel="alternate" hreflang="en-IN" href="{url}">
    <link rel="icon" href="/favicon.ico" sizes="32x32">
    <link rel="icon" type="image/svg+xml" href="/assets/images/logo.svg">
    <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&amp;family=Noto+Sans+Devanagari:wght@400;600;700&amp;display=swap">
    <link rel="stylesheet" href="/assets/css/style.css">
    <link rel="stylesheet" href="/assets/css/subpage.css">
    <script type="application/ld+json">
    {json.dumps(crumbs)}
    </script>
    <script type="application/ld+json">
    {json.dumps(items)}
    </script>
    <script type="application/ld+json">
    {json.dumps(faq)}
    </script>
{GA}</head>
<body>
'''
    body = f'''<header class="subhero">
    <div class="container">
        <div class="crumb"><a href="/">Home</a> / {html.escape(crumb)}</div>
        <div class="ic-lg">{icon(ic)}</div>
        <h1>{h1}</h1>
        <p>{lead}</p>
        <div class="hero-ctas">
            <a href="{WA}Hi%2C%20I%20need%20FASTag%20service" class="btn btn-wa">{icon("i-whatsapp")} WhatsApp us</a>
            <a href="tel:+919452181700" class="btn btn-ghost">{icon("i-phone")} +91 94521 81700</a>
        </div>
    </div>
</header>

<section class="section">
    <div class="container">
        <div class="prose" style="max-width:820px;margin:0 auto">
{intro_html}
        </div>
    </div>
</section>

<section class="section" style="background:var(--bg-2)">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">{html.escape(eyebrow)}</span><h2 class="section-title">{grid_title}</h2></div>
        <div class="related">
{chr(10).join(card(*c) for c in cards)}
        </div>
        <p class="center" style="margin-top:26px">{after_grid}</p>
    </div>
</section>

<section class="section" id="faq">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">FAQ</span><h2 class="section-title">{faq_title}</h2></div>
        <div class="faq-list" style="max-width:820px;margin:0 auto">
{faq_html(qa)}
        </div>
    </div>
</section>

'''
    out = pathlib.Path(path.strip("/")) / "index.html"
    out.write_text(head + NAV.lstrip("\n") + body + FOOT)
    print("wrote", out)


SERVICES = [
    ("i-tag", "New FASTag", "A new tag for any vehicle class, issued from a leading bank or NHAI and activated the same day. Share the RC on WhatsApp and we do the rest.", "/services/new-fastag", "Get a new FASTag"),
    ("i-zap", "Recharge & top-up", "Top up any bank's FASTag in minutes by UPI, card or cash, so you are never stopped at a plaza for a low balance.", "/services/fastag-recharge", "Recharge now"),
    ("i-id-card", "KYC & re-KYC", "Complete or update your FASTag KYC to RBI norms: pending KYC, mobile linking and address changes, before the tag is hotlisted.", "/services/fastag-kyc-update", "Update KYC"),
    ("i-shield", "Replacement & blacklist removal", "Damaged, lost or blacklisted tag? We replace faulty tags, clear hotlist status and handle closure and security-deposit refunds.", "/services/fastag-replacement", "Replace or unblock"),
    ("i-ticket", "NHAI Annual Pass", "The ₹3,000 pass for private cars, jeeps and vans: 200 National Highway trips or one year, linked to the tag you already have.", "/services/fastag-annual-pass", "Activate the pass"),
    ("i-search", "Status & balance check", "Find out whether your tag is active, low on balance or blacklisted before you reach the toll, and get whatever is wrong fixed.", "/services/fastag-status-check", "Check status"),
    ("i-receipt", "E-challan check", "See every pending traffic challan on your vehicle with date, offence and amount, and pay through the official channels only.", "/services/e-challan", "Check challans"),
]

page(
    path="/services/", crumb="Services",
    title="FASTag Services — New Tag, Recharge, KYC, Replacement & E-Challan",
    desc="Every FASTag service in one place: new tag for any vehicle, recharge on all banks, KYC update, replacement and blacklist removal, NHAI annual pass, status check and e-challan help. All India.",
    h1="Every FASTag service, <span class=\"hl\">one place</span>",
    lead="Issuing, recharging, fixing or upgrading: pick the service you need below, or just send us the vehicle number on WhatsApp and we will tell you which one it is.",
    ic="i-tag",
    intro_html='''            <p>Most FASTag problems look the same from the driver's seat: the barrier does not lift. Behind that one symptom there are seven different fixes, and the wrong one wastes a day. <strong>A tag with no balance needs a recharge; a tag with no KYC needs documents; a tag the bank has hotlisted needs a replacement</strong>, and no amount of recharging will revive it.</p>
            <p>The pages below cover each service on its own: what it costs, what we need from you, how long it takes and what to do when the usual route fails. If you would rather not diagnose it yourself, the WhatsApp button above is the fastest way in. Send the vehicle number and we will work out which service you actually need.</p>
            <div class="callout"><strong>We are an independent facilitator.</strong> FASTagService.in is not affiliated with NHAI, IHMCL, NPCI or any issuing bank. We work with tags from every NETC member bank and issue new ones from whichever issuer suits your vehicle and documents.</div>''',
    eyebrow="Services",
    grid_title='Pick the <span class="hl">service you need</span>',
    cards=SERVICES,
    after_grid='<a href="/pricing" class="btn btn-outline">See all charges</a> <a href="/banks/" class="btn btn-outline">Help by issuing bank</a> <a href="/tools/" class="btn btn-outline">Free tools</a>',
    faq_title="FASTag services &mdash; common questions",
    qa=[
        ("Which service do I need if my FASTag is not working at the toll?",
         "It depends on why. If the plaza display says low balance, you need a recharge. If it says blacklisted or hotlisted, the cause is usually pending KYC or a negative balance, which a KYC update or recharge clears within a few hours. If the tag is physically damaged or was issued by Paytm Payments Bank, it needs replacing. Send us the vehicle number and we will check which it is before you pay for anything."),
        ("Do I have to come to your office?",
         "No. Every service here runs over WhatsApp: you send the RC and ID photos, we handle the issuer's portal and courier or hand over the tag. Our office in Rahatani, Pimpri-Chinchwad is open for anyone nearby who prefers to visit."),
        ("How long does each service take?",
         "A recharge reflects within minutes. A KYC update or blacklist removal usually clears the same day once the documents are in. A new or replacement tag is issued the same day in Pune and Pimpri-Chinchwad, and reaches other cities by courier in two to four working days."),
        ("What do your services cost?",
         "Our charges are listed in full on the pricing page, and we tell you the total before you pay. Recharge amounts and the ₹3,000 annual pass go to the issuer or NHAI in full; our fee is only for the service around them."),
    ],
)

TOOLS = [
    ("i-rupee", "Annual Pass calculator", "Enter your monthly National Highway trips and average toll to see whether the ₹3,000 NHAI pass saves you money, and how many trips it takes to break even.", "/tools/fastag-annual-pass-calculator", "Open the calculator"),
    ("i-search", "FASTag status check", "Type your vehicle number and we check whether the tag is active, low on balance or blacklisted, and reply on WhatsApp with what to do next.", "/services/fastag-status-check", "Check a vehicle"),
    ("i-receipt", "E-challan check", "Send a vehicle number and get every pending challan listed with date, offence and amount, plus the official place to pay it.", "/services/e-challan", "Check challans"),
]

page(
    path="/tools/", crumb="Tools",
    title="FASTag Tools — Annual Pass Calculator, Status & Challan Check",
    desc="Free FASTag tools: the NHAI Annual Pass break-even calculator, a vehicle-number FASTag status check and an e-challan check. No login, no app, nothing stored.",
    h1="Free <span class=\"hl\">FASTag tools</span>",
    lead="Work out whether the annual pass is worth it, check a tag's status or look up pending challans. No login, no app to install, and your vehicle number is never stored.",
    ic="i-cpu",
    intro_html='''            <p>These are the small jobs people usually message us about before they need an actual service. The <strong>annual pass calculator</strong> runs entirely in your browser: nothing is sent anywhere. The <strong>status and challan checks</strong> work through WhatsApp, because a vehicle number is personal data and we would rather you choose to send it to us than have an open lookup form processing everyone's.</p>
            <div class="callout"><strong>Nothing here asks for an OTP, card number or UPI PIN.</strong> If a site or caller claiming to be FASTag support ever does, stop. Lookalike helplines exist specifically to collect those details from drivers in a hurry.</div>''',
    eyebrow="Tools",
    grid_title='Pick a <span class="hl">tool</span>',
    cards=TOOLS,
    after_grid='<a href="/services/" class="btn btn-outline">All FASTag services</a> <a href="/blog/" class="btn btn-outline">Guides &amp; explainers</a>',
    faq_title="FASTag tools &mdash; common questions",
    qa=[
        ("Is the annual pass calculator accurate?",
         "It uses the pass rules as published by NHAI: ₹3,000 for 200 National Highway toll crossings or one year, whichever comes first, for private cars, jeeps and vans. Your break-even depends on the tolls you actually pay, so enter a realistic average rather than the cheapest plaza on your route."),
        ("Why is the status check on WhatsApp instead of a form on the page?",
         "Because a registration number identifies a person. An open lookup form would mean our server processing vehicle data for anyone who typed a number in, including numbers that are not theirs. On WhatsApp you choose to send us your own number, and we answer the same way."),
        ("Do you store the vehicle numbers people send?",
         "Only inside the WhatsApp conversation itself, for as long as the enquiry is open. The calculator stores nothing at all; it has no server side."),
        ("Can I pay a challan through you?",
         "We will find the challan and point you to the official payment page for the issuing authority. We do not take challan payments ourselves, and no genuine FASTag or challan service will ask for your card details over the phone."),
    ],
)
