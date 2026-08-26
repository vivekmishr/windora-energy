#!/usr/bin/env python3
"""Generate the /cities/ hub and state pages, reusing the city dataset."""
import pathlib, re, importlib.util, collections

spec = importlib.util.spec_from_file_location("gc", "_gen_city.py")
gc = importlib.util.module_from_spec(spec)
# _gen_city writes files on import; that's fine (idempotent) but silence it
spec.loader.exec_module(gc)
CITIES = gc.CITIES
WA, PHONE_D = gc.WA, gc.PHONE_D

STATE_SLUG = {
 "Maharashtra":"maharashtra","Uttar Pradesh":"uttar-pradesh","Gujarat":"gujarat",
 "Rajasthan":"rajasthan","Haryana":"haryana","Tamil Nadu":"tamil-nadu",
 "Madhya Pradesh":"madhya-pradesh","Delhi":"delhi","Karnataka":"karnataka",
 "Telangana":"telangana","West Bengal":"west-bengal","Bihar":"bihar",
 "Chandigarh":"chandigarh","Punjab":"punjab","Kerala":"kerala",
 "Andhra Pradesh":"andhra-pradesh","Odisha":"odisha",
 "Uttarakhand":"uttarakhand","Jharkhand":"jharkhand",
 "Chhattisgarh":"chhattisgarh","Assam":"assam",
}
STATE_BLURB = {
 "Maharashtra":"Maharashtra carries more tolled highway than almost any other state — the Mumbai–Pune Expressway, Samruddhi Mahamarg and NH 48 all run through it. We're based in Pimpri-Chinchwad, so this is home ground.",
 "Uttar Pradesh":"UP has India's densest expressway network — Yamuna, Agra–Lucknow and Purvanchal are all fully tolled, and long expressway runs drain a FASTag balance fast.",
 "Gujarat":"Gujarat's freight corridors to Kandla and Mundra ports, plus the Delhi–Mumbai Expressway, make it one of India's heaviest commercial-toll states.",
 "Rajasthan":"Rajasthan sits on the Delhi–Mumbai and Delhi–Jaipur corridors, carrying both tourist and long-haul freight traffic across tolled highways.",
 "Haryana":"Haryana rings Delhi with tolled expressways — NH 48, KMP, Dwarka Expressway — used by NCR commuters every day.",
 "Tamil Nadu":"Tamil Nadu's port traffic from Chennai and Ennore, plus the NH 44 and NH 544 corridors, keep commercial toll volumes high year-round.",
 "Madhya Pradesh":"Central India's crossroads — the Delhi–Mumbai Expressway and NH 47 put Madhya Pradesh on major long-haul freight routes.",
 "Karnataka":"From the Bengaluru–Mysuru Expressway and NICE Road to the Ghats descent at Mangaluru, Karnataka's tolled corridors carry both IT-corridor commuters and port freight.",
 "Kerala":"NH 66 runs the length of Kerala's coast and NH 544 climbs through the Palakkad Gap — the two tolled arteries that carry the state's trade.",
 "Andhra Pradesh":"NH 16 crosses Andhra Pradesh end to end, linking Chennai and Kolkata, with Visakhapatnam and Vijayawada as its busiest freight junctions.",
 "Punjab":"NH 44 and the new Delhi–Amritsar–Katra Expressway carry Punjab's industrial output and heavy pilgrim traffic on fully tolled routes.",
 "Telangana":"Hyderabad's 158 km Outer Ring Road plus NH 44 and NH 65 make Telangana one of the most toll-intensive states for daily commuters.",
 "West Bengal":"From Kolkata's port corridors on NH 16 to the Siliguri gateway to the North-East, West Bengal carries some of India's most strategic tolled freight.",
}

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{desc}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <meta name="theme-color" content="#FFFFFF">
    <link rel="canonical" href="https://fasttagservice.in/{canon}">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:image" content="https://fasttagservice.in/assets/images/og-image.png">
    <meta property="og:url" content="https://fasttagservice.in/{canon}">
    <link rel="icon" type="image/svg+xml" href="../assets/images/logo.svg">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@700;800;900&family=Poppins:wght@400;500;600&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="../assets/css/style.css">
    <link rel="stylesheet" href="../assets/css/subpage.css">
    <script type="application/ld+json">
    {breadcrumb}
    </script>
</head>
<body>

<div class="loader" id="loader"><div class="spin"></div></div>

<nav class="navbar" id="navbar">
    <div class="container">
        <a href="../index.html" class="brand" aria-label="FASTag Service home">
            <img src="../assets/images/logo.svg" alt="FASTag Service logo">
            <span><span class="bt">FASTag<span class="in">Service</span></span><span class="bs">Issue · Recharge · KYC</span></span>
        </a>
        <ul class="nav-menu" id="navMenu">
            <li><a href="../index.html">Home</a></li>
            <li><a href="../index.html#services">Services</a></li>
            <li><a href="../cities/index.html">Cities</a></li>
            <li><a href="../index.html#banks">Banks</a></li>
            <li><a href="../blog/index.html">Guides</a></li>
            <li><a href="../index.html#contact" class="nav-cta">Get FASTag</a></li>
        </ul>
        <button class="hamburger" id="hamburger" aria-label="Menu"><span></span><span></span><span></span></button>
    </div>
</nav>

<header class="subhero">
    <div class="container">
        <div class="crumb">{crumb}</div>
        <div class="ic-lg"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-map"/></svg></div>
        <h1>{h1}</h1>
        <p>{lead}</p>
        <div class="hero-ctas">
            <a href="https://wa.me/{wa}?text=Hi%2C%20I%20need%20FASTag%20service" class="btn btn-wa"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp us</a>
            <a href="tel:+{wa}" class="btn btn-ghost"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> {phone_d}</a>
        </div>
    </div>
</header>
"""

FOOT = """
<footer class="footer">
    <div class="container">
        <div class="footer-grid">
            <div class="footer-brand">
                <a href="../index.html" class="brand"><img src="../assets/images/logo.svg" alt="FASTag Service" style="width:42px;height:42px"><span><span class="bt">FASTag<span class="in" style="color:var(--accent)">Service</span></span><span class="bs">Issue · Recharge · KYC</span></span></a>
                <p>Your one-stop FASTag partner — new tags, recharge, KYC, replacement, status checks and e-challan help for every vehicle, across India.</p>
                <div class="socials"><a href="https://wa.me/{wa}" aria-label="WhatsApp"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg></a><a href="tel:+{wa}" aria-label="Call"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg></a></div>
            </div>
            <div><h4>Services</h4><ul class="footer-links"><li><a href="../services/new-fastag.html">New FASTag</a></li><li><a href="../services/fastag-recharge.html">Recharge</a></li><li><a href="../services/fastag-kyc-update.html">KYC update</a></li><li><a href="../services/fastag-replacement.html">Replacement</a></li><li><a href="../services/fastag-annual-pass.html">Annual pass</a></li><li><a href="../services/fastag-status-check.html">Status check</a></li><li><a href="../services/e-challan.html">E-challan</a></li></ul></div>
            <div><h4>Company</h4><ul class="footer-links"><li><a href="../cities/index.html">All cities</a></li><li><a href="../pricing.html">Charges</a></li><li><a href="../tools/fastag-annual-pass-calculator.html">Pass calculator</a></li><li><a href="../index.html#banks">Banks</a></li><li><a href="../index.html#faq">FAQ</a></li><li><a href="../blog/index.html">Guides &amp; blog</a></li><li><a href="../index.html#contact">Contact</a></li></ul></div>
            <div class="footer-contact"><h4>Reach us</h4><div class="row"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg><span>{phone_d}</span></div><div class="row"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg><span>Shivraj Nagar, Rahatani, Pimpri-Chinchwad, Maharashtra 411017</span></div></div>
        </div>
        <div class="footer-bottom"><div>© <span id="year">2026</span> FASTagService.in — All rights reserved.</div><div>New FASTag · Recharge · KYC · Status · E-challan</div></div>
    </div>
    <div class="disclaimer"><div class="container">FASTagService.in is an independent FASTag service facilitator. We are not affiliated with, endorsed by, or an official channel of NHAI, IHMCL, NPCI, any issuing bank, or any traffic or transport authority. "FASTag" and bank names are trademarks of their respective owners.</div></div>
</footer>

<a href="https://wa.me/{wa}?text=Hi%2C%20I%20need%20help%20with%20FASTag" class="wa-float" aria-label="Chat on WhatsApp"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg></a>
<button class="to-top" id="toTop" aria-label="Back to top"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-up"/></svg></button>
<script src="../assets/js/main.js"></script>
</body>
</html>
"""

by_state = collections.OrderedDict()
for c in sorted(CITIES, key=lambda x: (x["state"], x["name"])):
    by_state.setdefault(c["state"], []).append(c)

# ---------- cities hub ----------
blocks = []
for state, cs in by_state.items():
    ss = STATE_SLUG[state]
    has_state_page = len(cs) >= 2
    heading = (f'<a href="../states/fastag-{ss}.html">{state}</a>' if has_state_page else state)
    chips = "\n".join(
        f'                <a class="area" href="fastag-{c["slug"]}.html"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg>{c["name"]}</a>'
        for c in cs)
    blocks.append(f'''        <div class="area-zone">
            <h3><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-map"/></svg> {heading}</h3>
            <div class="area-grid">
{chips}
            </div>
        </div>''')

hub = HEAD.format(
    title="FASTag Service Near You | City-Wise FASTag, Recharge &amp; E-Challan — All India",
    desc=f"FASTag service in {len(CITIES)}+ Indian cities — new tag, recharge, KYC, status check and e-challan help. Find your city and message us on WhatsApp.",
    canon="cities/index.html",
    breadcrumb='{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://fasttagservice.in/"},{"@type":"ListItem","position":2,"name":"Cities","item":"https://fasttagservice.in/cities/"}]}',
    crumb='<a href="../index.html">Home</a> / Cities',
    h1="FASTag service, city by city",
    lead=f"We handle FASTag for vehicles across India — {len(CITIES)} cities listed below, and plenty more besides. Pick yours, or just WhatsApp your vehicle number.",
    wa=WA, phone_d=PHONE_D)
hub += f'''
<section class="section">
    <div class="container">
        <div class="section-head center">
            <span class="eyebrow">Service areas</span>
            <h2 class="section-title">Find FASTag help in <span class="hl">your city</span></h2>
            <p class="section-lead">Grouped by state. Don't see your city? We still cover it — message us and we'll confirm.</p>
        </div>
{chr(10).join(blocks)}
    </div>
</section>
'''
hub += FOOT.format(wa=WA, phone_d=PHONE_D)
pathlib.Path("cities/index.html").write_text(hub)

# ---------- state pages ----------
st_dir = pathlib.Path("states"); st_dir.mkdir(exist_ok=True)
n_states = 0
for state, cs in by_state.items():
    if len(cs) < 2:
        continue
    ss = STATE_SLUG[state]
    n_states += 1
    cards = "\n".join(
        f'            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg></div>'
        f'<h3>{c["name"]}</h3><p>{c["rto"]} · FASTag, recharge, KYC and e-challan help.</p>'
        f'<a href="../cities/fastag-{c["slug"]}.html">FASTag in {c["name"]} <svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>'
        for c in cs)
    corridors = sorted({x for c in cs for x in c["corridors"]})
    corr_li = "\n".join(
        f'                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> {x}</li>'
        for x in corridors)
    page = HEAD.format(
        title=f"FASTag Service in {state} | New Tag, Recharge, KYC &amp; E-Challan",
        desc=f"FASTag service across {state} — new FASTag, recharge, KYC update, status check and e-challan help in {', '.join(c['name'] for c in cs[:5])} and more.",
        canon=f"states/fastag-{ss}.html",
        breadcrumb='{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://fasttagservice.in/"},{"@type":"ListItem","position":2,"name":"States","item":"https://fasttagservice.in/states/"},{"@type":"ListItem","position":3,"name":"FASTag in ' + state + '","item":"https://fasttagservice.in/states/fastag-' + ss + '.html"}]}',
        crumb=f'<a href="../index.html">Home</a> / <a href="../cities/index.html">Cities</a> / {state}',
        h1=f"FASTag service in {state}",
        lead=STATE_BLURB.get(state, f"FASTag issuance, recharge, KYC and e-challan help across {state}."),
        wa=WA, phone_d=PHONE_D)
    page += f'''
<section class="section">
    <div class="container">
        <div class="prose" style="max-width:820px;margin:0 auto">
            <h2>Toll corridors across {state}</h2>
            <p>These are the tolled routes most used by {state} vehicles — all of them run on FASTag:</p>
            <ul class="ticks">
{corr_li}
            </ul>
            <h2>What we handle</h2>
            <p>New FASTag issuance for every vehicle class, instant recharge across all NETC banks, KYC and re-KYC, replacement of damaged or blacklisted tags, status and balance checks, the NHAI annual pass, and e-challan lookups — all for {state} vehicles, mostly over WhatsApp.</p>
            <div class="callout"><strong>Based in Maharashtra, serving all of {state}.</strong> Our counter is in Pimpri-Chinchwad, but recharge, KYC, status checks and challan lookups are handled remotely — just send your vehicle number.</div>
        </div>
    </div>
</section>

<section class="section" style="background:var(--bg-2)">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">{state}</span><h2 class="section-title">Cities we cover in {state}</h2></div>
        <div class="related">
{cards}
        </div>
        <p class="center" style="margin-top:26px"><a href="../cities/index.html" class="btn btn-outline">See all cities</a></p>
    </div>
</section>
'''
    page += FOOT.format(wa=WA, phone_d=PHONE_D)
    (st_dir / f"fastag-{ss}.html").write_text(page)

print(f"cities hub + {n_states} state pages generated")
