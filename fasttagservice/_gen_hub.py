#!/usr/bin/env python3
"""Generate the /cities/ hub and state pages, reusing the city dataset."""
import pathlib, re, importlib.util, collections

spec = importlib.util.spec_from_file_location("gc", "_gen_city.py")
gc = importlib.util.module_from_spec(spec)
# _gen_city writes files on import; that's fine (idempotent) but silence it
spec.loader.exec_module(gc)
CITIES = gc.CITIES
WA, PHONE_D = gc.WA, gc.PHONE_D

import html, json

GEO_STRIP = ('        <div class="footer-geo"><span>Popular areas:</span><a href="/pune">Pune</a><a href="/cities/fastag-mumbai">Mumbai</a><a href="/cities/fastag-noida">Noida</a><a href="/cities/fastag-ambedkar-nagar">Ambedkar Nagar</a><a href="/cities/fastag-ahmedabad">Ahmedabad</a><a href="/cities/fastag-vadodara">Vadodara (Baroda)</a><a href="/cities/fastag-mehsana">Mehsana</a><a href="/cities/fastag-patan">Patan</a><a href="/states/fastag-maharashtra">Maharashtra</a><a href="/states/fastag-uttar-pradesh">Uttar Pradesh</a><a href="/states/fastag-gujarat">Gujarat</a><a href="/states/">All states</a></div>'
 '<div class="footer-geo"><span>By bank:</span><a href="/banks/sbi-fastag">SBI</a><a href="/banks/hdfc-fastag">HDFC</a><a href="/banks/icici-fastag">ICICI</a><a href="/banks/axis-bank-fastag">Axis</a><a href="/banks/kotak-fastag">Kotak</a><a href="/banks/idfc-first-fastag">IDFC FIRST</a><a href="/banks/bank-of-baroda-fastag">Bank of Baroda</a><a href="/banks/airtel-payments-bank-fastag">Airtel</a><a href="/banks/paytm-fastag-migration">Paytm</a><a href="/banks/">All banks</a></div>\n')

# Priority service areas, surfaced on the hubs and in the footer of every page.
# Focus cities (2026-11-24): name and RTO come from the city dataset so they
# never drift from the page; href and blurb are ours.
FOCUS = [
 ("pune", "/pune", "Mumbai–Pune Expressway, NH 48 and the Nashik corridor"),
 ("mumbai", "/cities/fastag-mumbai", "the entry-point plazas, Atal Setu, Coastal Road and the Pune and Nashik expressways"),
 ("noida", "/cities/fastag-noida", "Yamuna Expressway, NH 9 and the EPE ring"),
 ("ambedkar-nagar", "/cities/fastag-ambedkar-nagar", "the Purvanchal Expressway through Akbarpur and Tanda"),
 ("ahmedabad", "/cities/fastag-ahmedabad", "NH 48, the Vadodara Expressway and the Delhi–Mumbai Expressway"),
 ("vadodara", "/cities/fastag-vadodara", "NH 48 and the Ahmedabad–Vadodara and Delhi–Mumbai expressways"),
 ("mehsana", "/cities/fastag-mehsana", "NH 48 to Ahmedabad and Palanpur, NH 68 to Patan"),
 ("patan", "/cities/fastag-patan", "NH 68 to Mehsana and NH 27 at Radhanpur"),
]
_BY = {c["slug"]: c for c in CITIES}
PRIORITY = [(_BY[s]["name"], h, _BY[s]["rto"], bl) for s, h, bl in FOCUS]


def faq_section(heading, qa, eyebrow="FAQ"):
    items = "\n".join(
        '                <div class="faq-item">\n'
        '                    <button class="faq-q" type="button">' + html.escape(q) +
        '<svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-chevron-down"/></svg></button>\n'
        '                    <div class="faq-a"><p>' + html.escape(a) + '</p></div>\n'
        '                </div>'
        for q, a in qa)
    return ('\n<section class="section" id="faq">\n    <div class="container">\n'
            '        <div class="section-head center"><span class="eyebrow">' + eyebrow +
            '</span><h2 class="section-title">' + heading + '</h2></div>\n'
            '        <div class="faq-list" style="max-width:820px;margin:0 auto">\n'
            + items + '\n        </div>\n    </div>\n</section>\n')


def faq_ld(qa):
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return ('    <script type="application/ld+json">\n    '
            + json.dumps(ld, ensure_ascii=False) + '\n    </script>\n')


def state_ld(state, ss, cs):
    import json as _j
    ld = {"@context": "https://schema.org", "@type": "Service",
          "name": "FASTag service in " + state,
          "serviceType": "FASTag issuance, recharge, KYC, status check and e-challan assistance",
          # State pages describe a remotely delivered service, not a place of
          # business -- see LOCAL_BUSINESS_PAGES in _gen_city.py.
          "provider": {"@type": "Organization", "@id": "https://fasttagservice.in/#organization",
                       "name": "FASTag Service", "url": "https://fasttagservice.in/",
                       "telephone": "+91-94521-81700"},
          "areaServed": [{"@type": "State", "name": state}] +
                        [{"@type": "City", "name": c["name"]} for c in cs],
          "url": "https://fasttagservice.in/states/fastag-" + ss + ".html"}
    return ('    <script type="application/ld+json">\n    '
            + _j.dumps(ld, ensure_ascii=False) + '\n    </script>\n')


# ---------------------------------------------------------------------------
# State-page content variation. Same problem the city pages had: the prose and
# the five FAQs were fixed, so state pages sat at 80-82% similarity to each
# other (42 of 78 pairs over 50%). Same remedy — pools drawn deterministically
# from the state slug, with a de-collision pass.
# ---------------------------------------------------------------------------
import hashlib as _shl
import random as _srnd


def _srng(slug, seed=0):
    return _srnd.Random(int(_shl.sha1(("st:%s#%d" % (slug, seed)).encode()).hexdigest()[:12], 16))


def _sfacts(state, cs, corridors):
    names = [c["name"] for c in cs]
    rtos = sorted({c["rto"].split(",")[0].strip() for c in cs})
    return dict(
        st=state, n=len(cs),
        c1=names[0], c2=names[1] if len(names) > 1 else names[0],
        cities_txt=(", ".join(names[:-1]) + " and " + names[-1]) if len(names) > 1 else names[0],
        cities5=", ".join(names[:5]),
        corr1=corridors[0],
        corr_txt=(", ".join(corridors[:3]) + " and " + corridors[3]) if len(corridors) > 3
                 else (", ".join(corridors[:-1]) + " and " + corridors[-1]) if len(corridors) > 1
                 else corridors[0],
        rtos=", ".join(rtos[:5]),
        phone=PHONE_D,
    )


ST_FAQ_POOL = [
 ("Do you provide FASTag service across all of {st}?",
  "Yes. We cover {cities5} and the towns around them, and we handle vehicles registered anywhere in {st}. "
  "Issuance, recharge, KYC, status checks and e-challan lookups are all done over WhatsApp, so where you are "
  "in the state makes no difference to how fast it gets sorted."),

 ("Which toll corridors in {st} run on FASTag?",
  "All of them. The main tolled routes here include {corr_txt}, and every NETC lane on them is cashless. Some "
  "are conventional plazas and some are closed, distance-based expressways where the charge is deducted at the "
  "exit instead of along the way."),

 ("Can you issue a FASTag for a {st} vehicle without me travelling?",
  "Yes. Send a photo of the RC and the vehicle number on WhatsApp. We confirm the correct vehicle class, issue "
  "the tag from whichever NETC bank suits you, and arrange collection or delivery. Vehicles on the {rtos} series "
  "are routine for us."),

 ("My FASTag went blacklisted while driving in {st}. What now?",
  "A tag is blacklisted for low balance, incomplete or expired KYC, or because the issuer hotlisted it. Send us "
  "the vehicle number and we identify which of the three it is, clear the balance or KYC side the same day, and "
  "replace the tag if it is physically damaged."),

 ("Do you charge more for service outside the big {st} cities?",
  "No. Recharge, KYC, status checks and challan lookups are remote work, so the charge is the same whether you "
  "are in a metro or a district town. Our charges are published, and we tell you the cost before we start rather "
  "than after."),

 ("Does a FASTag issued in {st} work in other states?",
  "Yes, everywhere. A NETC FASTag is read at every NETC plaza in the country regardless of which state issued it "
  "or which bank it came from. Nothing about the tag is tied to {st} — only the vehicle's registration is."),

 ("Which {st} cities do you cover?",
  "We list {n} in {st} with pages of their own — {cities_txt} — but the list is not a boundary. We handle "
  "vehicles from anywhere in the state, and if your town is not listed we still cover it. Send the vehicle number "
  "and we will confirm."),

 ("How long does a new FASTag take for a {st} vehicle?",
  "Usually the same day once we have the RC. The part that takes thought is the vehicle class, which we verify "
  "against the registration before anything is issued — a wrongly classed tag is billed at the wrong rate at "
  "every plaza in {st} and beyond."),

 ("What documents does a {st} vehicle need for a FASTag?",
  "The RC, one clear photo of the vehicle showing its number plate, and an owner ID — Aadhaar, PAN, driving "
  "licence or passport. Commercial vehicles also need the permit and fitness certificate. That is the complete list."),

 ("Do you handle commercial vehicles and fleets in {st}?",
  "Yes, and it is a large part of what we do here. For operators the two costly failures are a wrongly classed "
  "tag, which overcharges at every plaza, and a vehicle hotlisted mid-route with a load on board. We check class "
  "against each RC, recharge centrally, and provide statements you can reconcile against trips."),

 ("How do I check e-challans on a {st} vehicle?",
  "Send the vehicle number and we look up what is pending against it, with the date and where it was raised. We "
  "can look a challan up and explain it — we cannot cancel, reduce or waive one, and anybody claiming otherwise "
  "is not offering something you want."),

 ("Is the NHAI annual pass useful on {st} highways?",
  "It depends how much of your running is on National Highway fee plazas, because that is all the pass covers — "
  "and only for private, non-commercial cars, jeeps and vans. State-operated roads and some private expressways "
  "are charged from your balance as usual. Our calculator settles it from your own trip count."),

 ("How much FASTag balance should a {st} driver keep?",
  "Enough for a round trip rather than one leg. That matters most on closed, distance-based stretches, where the "
  "whole journey is deducted at the exit — a balance that clears an open plaza can still fail at an exit gantry, "
  "which is a far worse place to be stuck."),

 ("My town in {st} is not on your list. Do you still cover it?",
  "Yes. The city pages exist because those places have enough local toll detail to be worth writing up, not "
  "because coverage stops there. Recharge, KYC, status checks and challan lookups happen over WhatsApp, so the "
  "town makes no practical difference."),

 ("Can you complete FASTag KYC for a {st} vehicle remotely?",
  "In most cases yes — send the RC and one owner ID and we complete it with the issuer. Occasionally an issuer "
  "requires a verification step only the customer can do, and when that happens we tell you exactly what is "
  "needed rather than leaving it hanging."),

 ("Do toll rates differ from state to state?",
  "The rates do, because they are set per plaza by the concessionaire and revised periodically, but the FASTag "
  "does not care — the same tag is read the same way at every NETC plaza in India. What changes as you cross out "
  "of {st} is the fare, not the system."),
]

ST_CORR_LEAD = [
 "These are the tolled routes most used by {st} vehicles — all of them run on FASTag:",
 "{st}'s tolled network comes down to a handful of corridors. These are the ones that matter:",
 "Where {st} drivers actually pay toll, and all of it on FASTag lanes:",
 "The routes below carry most of {st}'s tolled traffic. Every one of them is cashless:",
]

ST_TOLLING = [
 "Not all of {st}'s tolled road works the same way. A conventional plaza charges a fixed fare as you pass, so a "
 "small balance gets you through. A closed, distance-based expressway reads your tag at the entry and deducts the "
 "whole journey at the exit — and if the balance will not cover it, you find out at an exit gantry with nowhere "
 "to pull over. Before any long run in {st}, it is worth a <a href=\"../services/fastag-status-check.html\">thirty-second status check</a>.",

 "There are two kinds of toll in {st} and they fail differently. At an open plaza the fare is fixed and deducted "
 "as you pass, so a thin balance usually survives. On a closed expressway the tag is read at entry and the full "
 "distance is charged at the exit, which is exactly where you do not want to discover a shortfall. A quick "
 "<a href=\"../services/fastag-status-check.html\">status check</a> before a long run costs nothing.",

 "Worth knowing before a long drive in {st}: open plazas and closed expressways behave differently. The first "
 "charges a set fare in passing. The second reads your tag on the way in and bills the whole distance on the way "
 "out, so the balance has to cover the entire journey before you join. We can "
 "<a href=\"../services/fastag-status-check.html\">check balance and status</a> in under a minute.",

 "{st} mixes conventional plazas with closed, distance-based expressways, and the difference decides how much "
 "balance you actually need. A plaza takes a fixed fare as you pass. An expressway reads the tag at entry and "
 "charges the full distance at the exit — fail there and there is no booth to argue at. "
 "<a href=\"../services/fastag-status-check.html\">Check the tag</a> before you set off.",
]

ST_HANDLE = [
 "New FASTag issuance for every vehicle class, instant recharge across all NETC banks, KYC and re-KYC, "
 "replacement of damaged or blacklisted tags, status and balance checks, the NHAI annual pass, and e-challan "
 "lookups — all for {st} vehicles, mostly over WhatsApp.",

 "Everything a tag needs, for any vehicle registered in {st}: issuing it in the right class, topping it up on "
 "any NETC bank, keeping KYC current, replacing it when it is damaged or hotlisted, checking status and balance, "
 "activating the annual pass where the vehicle qualifies, and looking up pending challans.",

 "For {st} vehicles we handle the lot — new tags in the correct class, recharge on any issuer, KYC and re-KYC, "
 "replacement and blacklist removal, status and balance checks, annual pass activation, and e-challan lookups. "
 "Almost none of it needs you to be anywhere in particular.",

 "Whatever stage the tag is at: issuing a new one against the RC, recharging it whoever the issuer is, fixing "
 "KYC before it hotlists the tag, replacing a damaged one, checking what the current status actually is, sorting "
 "the annual pass, or pulling up pending challans — all of it for {st} vehicles.",
]

ST_CALLOUT = [
 "<strong>Based in Maharashtra, serving all of {st}.</strong> Our counter is in Pimpri-Chinchwad, but recharge, "
 "KYC, status checks and challan lookups are handled remotely — just send your vehicle number.",

 "<strong>{st}, without the trip.</strong> The counter is in Pimpri-Chinchwad and the work is not. Everything "
 "except physically handing over a new tag is done over WhatsApp, wherever in {st} you are.",

 "<strong>Send the vehicle number first.</strong> That is all we need to tell you whether a {st} tag is active, "
 "what the balance is, and whether the problem is money, KYC or a hotlist — before anyone pays for anything.",

 "<strong>Distance is not a factor.</strong> We are based in Pimpri-Chinchwad, Maharashtra, but recharge, KYC, "
 "status checks and e-challan lookups for {st} vehicles all happen on WhatsApp and take the same time either way.",
]

ST_COVERAGE = [
 "The {n} cities below have pages of their own because each has enough local toll detail — its own corridors, "
 "plazas and RTO series — to be worth setting out properly. Coverage across {st} is not limited to them.",

 "Each of the {n} {st} cities listed here gets its own page with the corridors and plazas that actually affect "
 "it. If your town is not among them we still handle it; the list reflects where there is local detail worth writing down.",

 "We have written up {n} cities in {st} in detail, starting with {c1} and {c2}. The rest of the state is covered "
 "too — the pages exist where there is something specific to say about the local toll routes.",

 "{cities_txt} each have a page of their own covering the local corridors and plazas. That is where the detail "
 "is; the service itself reaches the whole of {st} regardless of which town you are in.",
]

_ST_PROSE = (("corr_lead", ST_CORR_LEAD), ("tolling", ST_TOLLING), ("handle", ST_HANDLE),
             ("callout", ST_CALLOUT), ("coverage", ST_COVERAGE))


def _st_draw(slug, seed=0):
    r = _srng(slug, seed)
    d = {"pool": tuple(sorted(r.sample(range(len(ST_FAQ_POOL)), 5))),
         "shuffle": r.randrange(1 << 30)}
    for k, pool in _ST_PROSE:
        d[k] = r.randrange(len(pool))
    return d


def _st_overlap(a, b):
    return (sum(a[k] == b[k] for k, _ in _ST_PROSE)
            + len(set(a["pool"]) & set(b["pool"])))


ST_MAX_OVERLAP = 3


def _st_assign(slugs):
    chosen, rerolled = {}, 0
    for sl in sorted(slugs):
        for seed in range(400):
            d = _st_draw(sl, seed)
            if all(_st_overlap(d, o) <= ST_MAX_OVERLAP for o in chosen.values()):
                chosen[sl] = d
                rerolled += (seed > 0)
                break
        else:
            chosen[sl] = _st_draw(sl, 0)
    return chosen, rerolled


def state_content(state, ss, cs, corridors, draws):
    d = draws[ss]
    f = _sfacts(state, cs, corridors)
    qa = [(q.format(**f), a.format(**f)) for q, a in (ST_FAQ_POOL[i] for i in d["pool"])]
    _srnd.Random(d["shuffle"]).shuffle(qa)
    out = {"qa": qa}
    for k, pool in _ST_PROSE:
        out[k] = pool[d[k]].format(**f)
    return out


STATE_SLUG = gc.STATE_SLUG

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
 "Bihar":"NH 19 and NH 31 carry Bihar's freight between Kolkata and the north, and the Ganga bridges and Patna's approaches put toll plazas on most routes in and out of the state.",
 "Odisha":"NH 16 crosses Odisha end to end on the Kolkata\u2013Chennai corridor, with the Bhubaneswar and Cuttack approaches and the port traffic feeding into it.",
 "Jharkhand":"NH 33 and NH 20 link Jharkhand's mining and steel belt to the ports, so the state's tolled corridors carry commercial traffic far more than cars.",
 "Assam":"NH 27 runs the length of the Brahmaputra valley and carries almost every road shipment into the North-East, which makes Assam's tolled highways some of the most strategically busy in the country.",
 "Chhattisgarh":"Chhattisgarh moves steel and coal. NH 30 and NH 53 through Raipur carry heavy commercial-vehicle traffic, and all of it runs on tolled road.",
 "Uttarakhand":"The Delhi\u2013Dehradun Expressway and NH 7 are tolled long before the hill roads begin, and Char Dham and Haridwar pilgrim traffic puts enormous seasonal pressure on those plazas.",
 "West Bengal":"From Kolkata's port corridors on NH 16 to the Siliguri gateway to the North-East, West Bengal carries some of India's most strategic tolled freight.",
}

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <script>document.documentElement.className+=" js";</script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{desc}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <meta name="theme-color" content="#10202B">
    <link rel="canonical" href="https://fasttagservice.in/{canon}">
    <meta property="og:type" content="website">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:image" content="https://fasttagservice.in/assets/images/og-image.png">
    <meta property="og:url" content="https://fasttagservice.in/{canon}">
    <meta property="og:site_name" content="FASTag Service">
    <meta property="og:locale" content="en_IN">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{desc}">
    <meta name="twitter:image" content="https://fasttagservice.in/assets/images/og-image.png">
    <link rel="alternate" hreflang="en-IN" href="https://fasttagservice.in/{canon}">
    <link rel="icon" href="/favicon.ico" sizes="32x32">
    <link rel="icon" type="image/svg+xml" href="/assets/images/logo.svg">
    <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
    <link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="/assets/css/fonts.css">
    <link rel="stylesheet" href="/assets/css/style.css">
    <link rel="stylesheet" href="/assets/css/subpage.css">
    <script type="application/ld+json">
    {breadcrumb}
    </script>
{extra_ld}    <!-- Google Analytics 4 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-8Y0YVRBM8Q"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());
      gtag('config', 'G-8Y0YVRBM8Q');
    </script>
</head>
<body>


<nav class="navbar" id="navbar">
    <div class="container">
        <a href="../index.html" class="brand" aria-label="FASTag Service home">
            <img src="/assets/images/logo.svg" alt="FASTag Service logo" width="36" height="36">
            <span><span class="bt">FASTag<span class="in">Service</span></span><span class="bs">Issue · Recharge · KYC</span></span>
        </a>
        <ul class="nav-menu" id="navMenu">
            <li><a href="../index.html">Home</a></li>
            <li><a href="../index.html#services">Services</a></li>
            <!-- Cities nav link hidden at the owner's request; remove this wrapper to restore. -->
            
            <li><a href="/banks/">Banks</a></li>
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
                <a href="../index.html" class="brand"><img src="/assets/images/logo.svg" alt="FASTag Service" width="42" height="42"><span><span class="bt">FASTag<span class="in" style="color:var(--accent)">Service</span></span><span class="bs">Issue · Recharge · KYC</span></span></a>
                <p>Your one-stop FASTag partner — new tags, recharge, KYC, replacement, status checks and e-challan help for every vehicle, across India.</p>
                <div class="socials"><a href="https://wa.me/{wa}" aria-label="WhatsApp"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg></a><a href="tel:+{wa}" aria-label="Call"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg></a></div>
            </div>
            <div><h3>Services</h3><ul class="footer-links"><li><a href="../services/new-fastag.html">New FASTag</a></li><li><a href="../services/fastag-recharge.html">Recharge</a></li><li><a href="../services/fastag-kyc-update.html">KYC update</a></li><li><a href="../services/fastag-replacement.html">Replacement</a></li><li><a href="../services/fastag-annual-pass.html">Annual pass</a></li><li><a href="../services/fastag-status-check.html">Status check</a></li><li><a href="../services/e-challan.html">E-challan</a></li></ul></div>
            <div><h3>Company</h3><ul class="footer-links"><li><a href="../cities/index.html">All cities</a></li><li><a href="../banks/index.html">FASTag by bank</a></li><li><a href="../pricing.html">Charges</a></li><li><a href="../tools/fastag-annual-pass-calculator.html">Pass calculator</a></li><li><a href="../index.html#faq">FAQ</a></li><li><a href="../blog/index.html">Guides &amp; blog</a></li><li><a href="/help/">FASTag Hindi me</a></li><li><a href="/about">About us</a></li><li><a href="/contact">Contact</a></li></ul></div>
            <div class="footer-contact"><h3>Reach us</h3><div class="row"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg><span>{phone_d}</span></div><div class="row"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg><span>Shivraj Nagar, Rahatani, Pimpri-Chinchwad, Maharashtra 411017</span></div></div>
        </div>
        <div class="footer-geo"><span>Popular areas:</span><a href="/pune">Pune</a><a href="/cities/fastag-mumbai">Mumbai</a><a href="/cities/fastag-noida">Noida</a><a href="/cities/fastag-ambedkar-nagar">Ambedkar Nagar</a><a href="/cities/fastag-ahmedabad">Ahmedabad</a><a href="/cities/fastag-vadodara">Vadodara (Baroda)</a><a href="/cities/fastag-mehsana">Mehsana</a><a href="/cities/fastag-patan">Patan</a><a href="/states/fastag-maharashtra">Maharashtra</a><a href="/states/fastag-uttar-pradesh">Uttar Pradesh</a><a href="/states/fastag-gujarat">Gujarat</a><a href="/states/">All states</a></div>
        <div class="footer-geo"><span>By bank:</span><a href="/banks/sbi-fastag">SBI</a><a href="/banks/hdfc-fastag">HDFC</a><a href="/banks/icici-fastag">ICICI</a><a href="/banks/axis-bank-fastag">Axis</a><a href="/banks/kotak-fastag">Kotak</a><a href="/banks/idfc-first-fastag">IDFC FIRST</a><a href="/banks/bank-of-baroda-fastag">Bank of Baroda</a><a href="/banks/airtel-payments-bank-fastag">Airtel</a><a href="/banks/paytm-fastag-migration">Paytm</a><a href="/banks/">All banks</a></div>
        <div class="footer-bottom"><div>© <span id="year">2026</span> FASTagService.in — All rights reserved.</div><div><a href="/about">About</a> · <a href="/contact">Contact</a> · <a href="/privacy-policy">Privacy policy</a> · <a href="/refund-policy">Refunds</a> · <a href="/terms">Terms</a> · <a href="/hi/" lang="hi">हिंदी</a></div></div>
    </div>
    <div class="disclaimer"><div class="container">FASTagService.in is an independent FASTag service facilitator. We are not affiliated with, endorsed by, or an official channel of NHAI, IHMCL, NPCI, any issuing bank, or any traffic or transport authority. "FASTag" and bank names are trademarks of their respective owners.</div></div>
</footer>

<div class="mbar" aria-label="Quick contact">
  <a class="btn btn-ghost" href="tel:+919452181700"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> Call</a>
  <a class="btn btn-wa" href="https://wa.me/{wa}?text=Hi%2C%20I%20need%20help%20with%20FASTag" target="_blank" rel="noopener"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp</a>
</div>
<script src="/assets/js/main.js"></script>
</body>
</html>
"""

by_state = collections.OrderedDict()
for c in sorted(CITIES, key=lambda x: (x["state"], x["name"])):
    by_state.setdefault(c["state"], []).append(c)

HUB_QA = [('How do I find FASTag service in my city?', 'Pick your city from the list on this page and you will get the toll corridors, plazas, RTO series and local detail for it. If your city is not listed we almost certainly still cover it - send your vehicle number on WhatsApp and we will confirm.'), ('Is the service different in different cities?', 'The work is the same everywhere: issuance, recharge, KYC, replacement, status checks and e-challan lookups. What changes city to city is which plazas and expressways you actually pay at, and that is what each city page sets out.'), ('Do I have to be in Pimpri-Chinchwad, where you are based?', 'No. Our counter is at Shivraj Nagar, Rahatani, Pimpri-Chinchwad, but recharge, KYC, status checks and challan lookups are all handled remotely over WhatsApp. Only an in-person tag collection needs you to be nearby.'), ('Which areas do you handle most?', 'Noida, Greater Noida, Delhi, Pune, Ayodhya and Ambedkar Nagar see the most of our work, along with the rest of Uttar Pradesh and Maharashtra. Each of those has a page of its own with the local plaza and corridor detail.')]

# ---------- cities hub ----------
blocks = []
for state, cs in by_state.items():
    ss = STATE_SLUG[state]
    has_state_page = state not in ("Delhi", "Chandigarh")
    heading = (f'<a href="../states/fastag-{ss}.html">{state}</a>' if has_state_page else state)
    chips = "\n".join(
        f'                <a class="area" href="{gc.HREF.get(c["slug"], "fastag-" + c["slug"] + ".html")}"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg>{c["name"]}</a>'
        for c in cs)
    blocks.append(f'''        <div class="area-zone">
            <h3><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-map"/></svg> {heading}</h3>
            <div class="area-grid">
{chips}
            </div>
        </div>''')

hub = HEAD.format(
    title="FASTag Service Near You — City-Wise Help Across India",
    desc=f"FASTag service in {len(CITIES)}+ Indian cities — new tag, recharge, KYC, status check and e-challan help. Find your city and message us on WhatsApp.",
    canon="cities/index.html",
    breadcrumb='{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://fasttagservice.in/"},{"@type":"ListItem","position":2,"name":"Cities","item":"https://fasttagservice.in/cities/"}]}',
    crumb='<a href="../index.html">Home</a> / Cities',
    h1="FASTag service, city by city",
    lead=f"We handle FASTag for vehicles across India — {len(CITIES)} cities listed below, and plenty more besides. Pick yours, or just WhatsApp your vehicle number.",
    wa=WA, phone_d=PHONE_D,
    extra_ld=faq_ld(HUB_QA))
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

<section class="section" style="background:var(--bg-2)">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">Priority areas</span><h2 class="section-title">Where we do the most work</h2><p class="section-lead">These are the service areas we cover in the most depth — local plazas, corridors and RTO detail on every one.</p></div>
        <div class="related">
{chr(10).join('            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg></div><h3>' + nm + '</h3><p>' + rto + ' · ' + (blurb[:1].upper() + blurb[1:]) + '.</p><a href="' + href + '">FASTag in ' + nm + ' <svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>' for nm, href, rto, blurb in PRIORITY)}
        </div>
        <p class="center" style="margin-top:26px"><a href="../states/index.html" class="btn btn-outline">Browse by state</a></p>
    </div>
</section>
'''
hub += faq_section("Finding FASTag service near you", HUB_QA)
hub += FOOT.format(wa=WA, phone_d=PHONE_D)
pathlib.Path("cities/index.html").write_text(hub)

# ---------- state pages ----------
st_dir = pathlib.Path("states"); st_dir.mkdir(exist_ok=True)
n_states = 0
# Delhi and Chandigarh are city-states: the city page already is the state page,
# and a second one would compete with it for the same query. Everywhere else
# gets a state page even with one city listed, because we serve the whole state
# regardless of how many of its cities have pages of their own.
SKIP_STATE_PAGE = {"Delhi", "Chandigarh"}
STATE_PAGES = [st for st in by_state if st not in SKIP_STATE_PAGE]
ST_DRAWS, ST_REROLLED = _st_assign([STATE_SLUG[st] for st in STATE_PAGES])

for state, cs in by_state.items():
    if state in SKIP_STATE_PAGE:
        continue
    ss = STATE_SLUG[state]
    n_states += 1
    cards = "\n".join(
        f'            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg></div>'
        f'<h3>{c["name"]}</h3><p>{c["rto"]} · FASTag, recharge, KYC and e-challan help.</p>'
        f'<a href="{"../pune.html" if c["slug"]=="pune" else "../cities/fastag-" + c["slug"] + ".html"}">FASTag in {c["name"]} <svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>'
        for c in cs)
    corridors = sorted({x for c in cs for x in c["corridors"]})
    corr_li = "\n".join(
        f'                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> {x}</li>'
        for x in corridors)
    sv = state_content(state, ss, cs, corridors, ST_DRAWS)
    qa = sv["qa"]
    in_state = [x for x in PRIORITY if x[0] in {c["name"] for c in cs}]
    prio_block = ("" if not in_state else
        '            <h2>Where we go deepest in ' + state + '</h2>\n'
        '            <p>These are the ' + state + ' areas we cover in the most detail, down to the individual plazas you pass:</p>\n'
        '            <ul class="ticks">\n' + "\n".join(
            '                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> '
            '<a href="' + h + '"><strong>' + nm + '</strong></a> (' + rt + ') — ' + bl + '</li>'
            for nm, h, rt, bl in in_state) + '\n            </ul>\n')
    page = HEAD.format(
        title=(f"FASTag Service in {state} — New Tag, Recharge, KYC"
               if len(f"FASTag Service in {state} — New Tag, Recharge, KYC") <= 60
               else f"FASTag Service in {state} — Recharge, KYC"),
        desc=(f"FASTag service across {state} — new tag, recharge, KYC, status check and "
              f"e-challan help in {', '.join(c['name'] for c in cs[:3])} and more."),
        canon=f"states/fastag-{ss}.html",
        breadcrumb='{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://fasttagservice.in/"},{"@type":"ListItem","position":2,"name":"States","item":"https://fasttagservice.in/states/"},{"@type":"ListItem","position":3,"name":"FASTag in ' + state + '","item":"https://fasttagservice.in/states/fastag-' + ss + '.html"}]}',
        crumb=f'<a href="../index.html">Home</a> / <a href="../cities/index.html">Cities</a> / {state}',
        h1=f"FASTag service in {state}",
        lead=STATE_BLURB.get(state, f"FASTag issuance, recharge, KYC and e-challan help across {state}."),
        wa=WA, phone_d=PHONE_D,
        extra_ld=faq_ld(qa) + state_ld(state, ss, cs))
    page += f'''
<section class="section">
    <div class="container">
        <div class="prose" style="max-width:820px;margin:0 auto">
            <h2>Toll corridors across {state}</h2>
            <p>{sv['corr_lead']}</p>
            <ul class="ticks">
{corr_li}
            </ul>
            <h2>Open plazas or closed expressways — it changes what you need on the tag</h2>
            <p>{sv['tolling']}</p>
{prio_block}
            <h2>What we handle</h2>
            <p>{sv['handle']}</p>
            <div class="callout">{sv['callout']}</div>
        </div>
    </div>
</section>

<section class="section" style="background:var(--bg-2)">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">{state}</span><h2 class="section-title">Cities we cover in {state}</h2></div>
        <p class="section-lead center" style="max-width:760px;margin:0 auto 26px">{sv['coverage']}</p>
        <div class="related">
{cards}
        </div>
        <p class="center" style="margin-top:26px"><a href="../cities/index.html" class="btn btn-outline">See all cities</a></p>
    </div>
</section>
'''
    page += faq_section(f"FASTag in {state} — common questions", qa)
    page += FOOT.format(wa=WA, phone_d=PHONE_D)
    (st_dir / f"fastag-{ss}.html").write_text(page)

print(f"cities hub + {n_states} state pages generated")

# ---------- /states/ hub ----------
# The state-page breadcrumbs point at https://fasttagservice.in/states/, so this
# page has to exist; it also gives every state page a second inbound link.
st_pages = [(st, STATE_SLUG[st], cs) for st, cs in by_state.items()
            if st not in SKIP_STATE_PAGE]
st_pages.sort(key=lambda x: -len(x[2]))

STATES_QA = [
 ("Which states do you cover for FASTag service?",
  "We handle vehicles registered anywhere in India. The states listed on this page are the ones where we cover "
  "enough cities to map the toll corridors in detail - Uttar Pradesh and Maharashtra most of all. If your state "
  "is not listed, send your vehicle number on WhatsApp and we will still sort the tag."),
 ("Does the FASTag work in every state?",
  "Yes. A NETC FASTag is valid at every NETC plaza in the country regardless of which state issued it or which "
  "bank it came from. What differs by state is the toll structure you meet - conventional plazas in some places, "
  "closed distance-based expressways in others."),
 ("Do I need a different FASTag if I move to another state?",
  "No. The tag is tied to the vehicle, not to a state. You only need to change anything if the vehicle is "
  "re-registered with a new number, in which case the old tag has to be closed and a fresh one issued against "
  "the new RC - which we can do for you."),
 ("Which states do you do the most work in?",
  "Uttar Pradesh and Maharashtra. In UP that means Noida, Greater Noida, Ayodhya, Ambedkar Nagar and Lucknow; in "
  "Maharashtra it is Pune and Pimpri-Chinchwad, where our counter is. Delhi and the rest of NCR are covered in the "
  "same depth."),
]

cards = "\n".join(
 f'            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-map"/></svg></div>'
 f'<h3>{st}</h3><p>{len(cs)} cities covered · {", ".join(c["name"] for c in cs[:3])} and more.</p>'
 f'<a href="fastag-{ss}.html">FASTag in {st} <svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>'
 for st, ss, cs in st_pages)

prio_cards = "\n".join(
 f'            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg></div>'
 f'<h3>{nm}</h3><p>{rto} · {(bl[:1].upper() + bl[1:])}.</p>'
 f'<a href="{h}">FASTag in {nm} <svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>'
 for nm, h, rto, bl in PRIORITY)

sp = HEAD.format(
    title="FASTag Service by State — All India Coverage",
    desc=f"FASTag service across {len(st_pages)} Indian states — new tag, recharge, KYC, status check and e-challan help. Pick your state and message us on WhatsApp.",
    canon="states/index.html",
    breadcrumb='{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://fasttagservice.in/"},{"@type":"ListItem","position":2,"name":"States","item":"https://fasttagservice.in/states/"}]}',
    extra_ld=faq_ld(STATES_QA),
    crumb='<a href="../index.html">Home</a> / States',
    h1="FASTag service, state by state",
    lead="A NETC FASTag works at every plaza in the country — but what you actually pay, and where, depends on the corridors you drive. Pick your state for the local picture.",
    wa=WA, phone_d=PHONE_D)
city_state_cards = "\n".join(
 f'            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-pin"/></svg></div>'
 f'<h3>{st}</h3><p>{cs[0]["rto"]} &middot; A city-state &mdash; the city page covers the whole of it.</p>'
 f'<a href="../cities/fastag-{cs[0]["slug"]}.html">FASTag in {st} <svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>'
 for st, cs in by_state.items() if st in SKIP_STATE_PAGE)

sp += f'''
<section class="section">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">Coverage</span><h2 class="section-title">States we map in <span class="hl">detail</span></h2><p class="section-lead">Each state page lists the tolled corridors that matter there and every city we cover in it.</p></div>
        <div class="related">
{cards}
        </div>
        <h3 class="center" style="margin:38px 0 18px">Union territories and city-states</h3>
        <div class="related">
{city_state_cards}
        </div>
        <p class="center" style="margin-top:26px"><a href="../cities/index.html" class="btn btn-outline">See all {len(CITIES)} cities</a></p>
    </div>
</section>

<section class="section" style="background:var(--bg-2)">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">Priority areas</span><h2 class="section-title">Where we go deepest</h2></div>
        <div class="related">
{prio_cards}
        </div>
    </div>
</section>
'''
sp += faq_section("FASTag across states — common questions", STATES_QA)
sp += FOOT.format(wa=WA, phone_d=PHONE_D)
pathlib.Path("states/index.html").write_text(sp)
print("states hub generated")
