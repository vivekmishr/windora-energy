#!/usr/bin/env python3
"""Generate the /banks/ hub and one page per major FASTag issuer.

People search "SBI FASTag recharge", "HDFC FASTag KYC", "how to close a Paytm
FASTag" far more than they search for a facilitator by name. The site said it
worked with every issuer but had no page per issuer, so none of that traffic
had anywhere to land.

Two rules hold throughout, and they matter more than the SEO:

1. We are not these banks and must never read as though we are. Every page
   carries an explicit independence notice above the fold, uses no bank
   branding or logo, and names the bank only to describe whose tag we are
   helping with -- which is what the trademark disclaimer in the footer already
   sets out.

2. No invented customer care numbers. A wrong support number for a bank is a
   genuine hazard: at best a wasted call, at worst a number someone else has
   set up to harvest card details. Every page points at the issuer's own app,
   passbook or website for that, and says plainly that we will not quote one.
"""
import pathlib, html, json, hashlib, random, importlib.util, sys, io

_b, sys.stdout = sys.stdout, io.StringIO()
spec = importlib.util.spec_from_file_location("gh", "_gen_hub.py")
gh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gh)
sys.stdout = _b
HEAD, FOOT, WA, PHONE_D = gh.HEAD, gh.FOOT, gh.WA, gh.PHONE_D

BANKS = [
 dict(slug="sbi-fastag", bank="SBI", full="State Bank of India", issuer="SBI FASTag",
      lead="SBI issues one of the most widely held FASTags in the country, and it is the one we are asked about most.",
      body="SBI's tag is a prepaid instrument in its own right rather than a direct debit from your savings account, which is the detail that catches people out: money in the SBI account is not money on the tag. The balance has to be loaded, and a tag that stops working at a plaza with a healthy bank balance behind it is almost always either an unloaded tag or a KYC lapse."),
 dict(slug="hdfc-fastag", bank="HDFC Bank", full="HDFC Bank", issuer="HDFC Bank FASTag",
      lead="HDFC Bank issues FASTags for private and commercial vehicles alike, and runs a large share of the fleet tags on Indian highways.",
      body="HDFC's issuance is straightforward once the vehicle class is right, and that is where most of the avoidable cost sits. Class is decided by vehicle category and axle count, not by what the tag looks like, and a commercial vehicle issued on a car-class tag is overcharged at every plaza until it is corrected."),
 dict(slug="icici-fastag", bank="ICICI Bank", full="ICICI Bank", issuer="ICICI Bank FASTag",
      lead="ICICI Bank is a long-standing NETC issuer with a large base of private-car FASTags.",
      body="ICICI tags are commonly recharged through the bank's own app or UPI, and the usual failure is not the money at all. Incomplete or expired KYC hotlists a tag regardless of balance, and the plaza gives you the same unhelpful rejection either way. Checking which of the two it is takes under a minute and saves paying to fix the wrong thing."),
 dict(slug="axis-bank-fastag", bank="Axis Bank", full="Axis Bank", issuer="Axis Bank FASTag",
      lead="Axis Bank issues FASTags across vehicle classes and is a frequent choice for both personal and commercial use.",
      body="Axis tags behave like any other NETC tag at the plaza -- the lane cannot tell which bank issued it and does not care. What differs between issuers is how easily you can load the thing and how their KYC process fits your documents, which is the only basis on which the choice is worth making."),
 dict(slug="kotak-fastag", bank="Kotak Mahindra Bank", full="Kotak Mahindra Bank", issuer="Kotak FASTag",
      lead="Kotak Mahindra Bank issues FASTags for private and commercial vehicles through the NETC network.",
      body="As with every NETC issuer, a Kotak tag is read identically at every plaza in India. If a Kotak tag is being rejected, the cause is in one of three places -- balance, KYC, or an issuer hotlist -- and the fix is different for each, so it is worth establishing which before spending anything."),
 dict(slug="idfc-first-fastag", bank="IDFC FIRST Bank", full="IDFC FIRST Bank", issuer="IDFC FIRST Bank FASTag",
      lead="IDFC FIRST Bank is an active NETC issuer, common on newer vehicles issued through dealerships.",
      body="A lot of IDFC FIRST tags arrive fitted to a new vehicle rather than chosen by the owner, which means the first time many people think about the tag is when it stops working. If you have inherited one with a car purchase, it is worth checking that the KYC on it is in your name and complete before you need it at a plaza."),
 dict(slug="bank-of-baroda-fastag", bank="Bank of Baroda", full="Bank of Baroda", issuer="Bank of Baroda FASTag",
      lead="Bank of Baroda issues FASTags for all vehicle classes through the NETC network.",
      body="Bank of Baroda tags are widely used by commercial operators, where the thing that costs real money is the vehicle class rather than the issuer. Get the axle count wrong on the tag and every plaza charges the wrong rate for as long as the tag is in service, which adds up quietly across a fleet."),
 dict(slug="airtel-payments-bank-fastag", bank="Airtel Payments Bank", full="Airtel Payments Bank", issuer="Airtel Payments Bank FASTag",
      lead="Airtel Payments Bank issues FASTags linked to its payments-bank wallet rather than to a conventional savings account.",
      body="A payments-bank tag works at plazas exactly like any other NETC tag, but the wallet behind it has its own balance limits and KYC tiers set by RBI rules for payments banks. For most private cars that makes no practical difference. For a commercial operator moving larger sums it sometimes does, and it is worth knowing before you pick the issuer rather than after."),
 dict(slug="paytm-fastag-migration", bank="Paytm", full="Paytm Payments Bank", issuer="Paytm FASTag",
      lead="If you are holding an old Paytm Payments Bank FASTag that has stopped working, you are not doing anything wrong -- that tag most likely needs replacing rather than recharging.",
      body="Paytm Payments Bank was subject to regulatory action by the RBI, and FASTags issued by it could no longer be topped up or used in the way they had been. Holders were advised to close the old tag and obtain a fresh one from another NETC issuer rather than keep trying to load the old one. If yours is rejected at plazas no matter how much you try to add, this is almost certainly why, and no amount of recharging will fix it. What you need is a new tag against the same RC, and a closure request on the old one so any refundable deposit is not simply abandoned.",
      special=True),
]

SECOND = {'sbi-fastag': "The other SBI-specific thing worth knowing is scale. Because so many tags are on SBI, a lot of second-hand vehicles arrive with one already stuck to the windscreen in the previous owner's name. That tag is not yours, its KYC is not yours, and sooner or later it will be hotlisted or its balance will run down. If you have just bought a used car with an SBI tag on it, treat sorting that out as part of the purchase rather than a problem for later.", 'hdfc-fastag': 'HDFC is also one of the issuers we deal with most on fleet work, and the pattern there is consistent: operators who reconcile toll spend monthly spot a mis-classed tag within weeks, and operators who do not can run one for a year without noticing. If you have more than a handful of vehicles, ask us for statements rather than relying on a driver mentioning that a plaza charged oddly.', 'icici-fastag': 'ICICI tags also turn up frequently on vehicles bought through dealer tie-ups, which means the KYC on them is sometimes thinner than the owner assumes. That is fine until the day it is not. If you did not personally complete KYC on your ICICI tag, it is worth checking what is actually on file before a long drive rather than at a plaza halfway through one.', 'axis-bank-fastag': 'One practical Axis note: like most issuers, recharge posting is not always instantaneous, and a top-up made while already queuing at a plaza may not land in time. That is less an Axis fault than how the network settles, but it is exactly why we tell people to fund the tag before setting off rather than at the barrier.', 'kotak-fastag': 'Kotak tags are a smaller share of what we see, which has one practical consequence worth flagging: fewer people around you will have dealt with one, so informal advice at a plaza is less likely to be right. If a Kotak tag is misbehaving, check what the issuer actually shows rather than acting on what the driver in the next lane suggests.', 'idfc-first-fastag': 'A second thing follows from dealership-fitted tags: the recharge route is often whatever the dealer set up, not whatever suits you. If you cannot remember how to top the thing up, that is usually why, and it is worth sorting before the balance matters. We can recharge an IDFC FIRST tag on your behalf regardless of how it was originally configured.', 'bank-of-baroda-fastag': 'Bank of Baroda also serves a lot of first-time FASTag users, and the single most common misunderstanding we meet is the belief that the tag draws from the linked bank account automatically. It does not. The tag carries its own balance, and an account with money in it will not get you through a plaza if the tag itself is empty.', 'airtel-payments-bank-fastag': "The second Airtel-specific point is about getting your money back. Because the tag sits behind a payments-bank wallet rather than a conventional account, closing it and recovering the deposit follows the payments bank's own process, which is not the same as a scheduled bank's. We will tell you what that involves before you start, not after you have already peeled the tag off the windscreen.", 'paytm-fastag-migration': 'What we would steer you away from is any service offering to reactivate or revive an old Paytm Payments Bank tag for a fee. That is not something that can be done, whatever is claimed. The only legitimate path is closing the old tag and taking a fresh one from a current NETC issuer, and if somebody is charging you to restore the old one, stop and walk away.'}

FAQ_POOL = [
 ("How do I recharge a {issuer}?",
  "Send us the vehicle number and the amount on WhatsApp and we top the tag up, whichever NETC issuer it sits with. "
  "You can equally do it yourself through {bank}'s own app, UPI or net banking -- we are an alternative to the queue, "
  "not a replacement for the bank."),
 ("Is a {issuer} better than any other bank's FASTag?",
  "Not at the plaza, no. Every NETC tag is read the same way at every NETC lane in India, and the lane has no idea "
  "which bank issued it. The only real differences are how convenient the recharge route is for you and whether your "
  "documents suit that issuer's KYC. Anyone telling you one bank's tag works better on the road is selling something."),
 ("My {issuer} is not working at the toll plaza. Why?",
  "Three causes, and they look identical at the booth: the balance is too low, the KYC is incomplete or expired, or "
  "{bank} has hotlisted the tag. A balance top-up fixes only the first. Send us the vehicle number and we will tell "
  "you which of the three it actually is before you pay to fix the wrong one."),
 ("How do I complete KYC on a {issuer}?",
  "You need the RC for the vehicle and one owner ID -- Aadhaar, PAN, driving licence or passport -- plus the permit "
  "and fitness certificate for a commercial vehicle. Send those on WhatsApp and we complete the update with {bank}. "
  "Occasionally an issuer requires a step only the account holder can do, and we will say so rather than leave it hanging."),
 ("Can I replace a damaged {issuer}?",
  "Yes. If the tag is cracked, peeling, or no longer reading despite a good balance and valid KYC, replacement is the "
  "right fix. A FASTag is also designed to stop working once peeled off the windscreen, so one that has fallen off "
  "cannot simply be stuck back on -- it needs replacing against the same RC."),
 ("What is {bank}'s FASTag customer care number?",
  "We deliberately do not publish one. Support numbers change, and a wrong number for a bank is worse than no number "
  "at all -- there are people who set up lookalike helplines specifically to collect card and OTP details from drivers "
  "in a hurry. Get it from {bank}'s own app, your passbook, or by typing the bank's website address in yourself."),
 ("Do I need a different FASTag for each vehicle on {bank}?",
  "Yes. A FASTag is issued against one registration number and read off the windscreen it is fixed to, so it cannot be "
  "shared or moved between vehicles. For several vehicles we issue in bulk against an RC list with the class checked "
  "per vehicle."),
 ("Can you close a {issuer} and move me to another bank?",
  "Yes, and sometimes that is the right advice. Closure goes through {bank}'s own process, and the refundable security "
  "deposit is theirs to return, so we will tell you honestly what is recoverable and what is not before you start "
  "rather than after."),
 ("Does the NHAI annual pass work with a {issuer}?",
  "The pass is activated on an existing FASTag and is not tied to any particular issuer, so yes -- provided the vehicle "
  "qualifies. It covers private, non-commercial cars, jeeps and vans only, for 200 trips or one year on National "
  "Highway fee plazas. Commercial vehicles are not eligible whatever the issuer."),
 ("How long does a new {issuer} take?",
  "Usually the same day once we have the RC and have confirmed the vehicle class. The class check is the part worth "
  "waiting for -- a tag issued in the wrong class is billed at the wrong rate at every plaza until it is replaced."),
 ("Can I check a {issuer} balance without the bank's app?",
  "Yes. Send us the vehicle number and we check the balance and the tag's status with the issuer directly \u2014 "
  "active, hotlisted or blacklisted, and why. You do not need the tag ID, and you do not need to remember which "
  "login belongs to {bank}."),
 ("Is my money safe on a {issuer}?",
  "The balance sits with {bank} as a regulated issuer, under the same RBI rules as any other prepaid instrument, and "
  "the security deposit is refundable on closure through their process. What we would warn against is loading large "
  "sums onto a tag you rarely use \u2014 keep enough for the journeys you actually make."),
 ("Can a {issuer} be used on state expressways and not just national highways?",
  "Yes. NETC coverage is not limited to NHAI plazas \u2014 most state-operated and concessionaire-run tolled roads "
  "accept the same tag. What the issuer never changes is whether a given road is tolled at all."),
 ("What happens to my {issuer} if I sell the vehicle?",
  "The tag belongs to the registration, not to you, so it does not travel with you to a new car. Close it with "
  "{bank} and let the buyer arrange their own, otherwise toll from their journeys keeps coming off a balance you "
  "funded. We can handle the closure request and the new tag on the replacement vehicle."),
 ("Does {bank} charge for a replacement FASTag?",
  "Normally yes \u2014 a replacement is a fresh tag with its own cost and deposit, set by the issuer rather than by "
  "us. We will tell you what the total comes to before you commit, and if the problem turns out to be balance or "
  "KYC rather than the tag itself, we will tell you that instead and save you the money."),
 ("Can I have two FASTags on one vehicle?",
  "No, and you should not try. The One Vehicle One FASTag rule exists precisely because duplicate tags against one "
  "registration cause mis-reads and disputed deductions. If a second tag has been issued against your vehicle by "
  "mistake, one of them needs closing with the issuer."),
 ("Do I have to use {bank}'s own app to manage the tag?",
  "No. The app is one route, UPI and net banking are others, and we are a third \u2014 send us the vehicle number "
  "and we handle recharge, KYC and status checks without you logging in anywhere. Some things, like closure and "
  "deposit refunds, do have to go through {bank} themselves."),
 ("How do I know which bank issued the FASTag on my windscreen?",
  "Often you cannot tell by looking, and you do not need to. Send us the vehicle number and we identify the issuer "
  "from the tag record rather than from the sticker. That is usually the first step when somebody inherits a tag "
  "with a second-hand vehicle."),
 ("Is a {issuer} valid across state borders?",
  "Yes, everywhere in India. NETC is a national system and the tag is read identically in every state. Nothing about "
  "{bank} being your issuer limits where it works \u2014 only the balance and KYC do that."),
 ("What happens to the security deposit on a {issuer}?",
  "It is held by {bank} and is refundable when the tag is closed, through their closure process rather than ours. "
  "We will tell you what the deposit was and what is recoverable, but the money comes back from the bank, and we "
  "will not pretend otherwise."),
 ("Can you issue a {issuer} the same day?",
  "Usually, once we have the RC and have confirmed the vehicle class against it. That class check is the step worth "
  "not rushing \u2014 everything after it is quick, and getting it wrong is expensive for as long as the tag is in use."),
 ("My {issuer} was deducted twice at one plaza. What now?",
  "Double deductions happen and are disputable, but you need the evidence: the plaza, the time, and ideally the "
  "receipt. Send us the vehicle number and those details and we will tell you what {bank} will want in order to "
  "look at it, and whether it is worth pursuing for the amount involved."),
 ("Does a {issuer} expire?",
  "The tag itself has a working life rather than a hard expiry, but KYC does lapse and that has the same practical "
  "effect \u2014 a tag that stops being accepted. Physically, tags degrade with sun and washing, so one that has "
  "been on a windscreen for years and is reading intermittently is usually telling you it is done."),
 ("Can you help with a {issuer} on a commercial vehicle?",
  "Yes, and the class is the part that matters. It is set by vehicle category and axle count, so a goods vehicle "
  "issued on a car-class tag is overcharged at every plaza until it is replaced. Send the RC, permit and fitness "
  "certificate and we confirm the class with {bank} before anything is issued."),
]


CHOOSING = [
 "Which bank issued your tag changes nothing at the barrier \u2014 <a href=\"index.html\">here is why that is, and what actually does differ</a>.",
 "Wondering whether another issuer would serve you better? <a href=\"index.html\">The honest answer, and the only things worth comparing</a>.",
 "At the plaza every NETC tag is equal. <a href=\"index.html\">What separates issuers is duller than the marketing suggests</a>.",
 "Choosing between issuers matters far less than most pages imply \u2014 <a href=\"index.html\">the short version is on our banks hub</a>.",
]

WE_DO_LEAD = [
 "All of it runs over WhatsApp &mdash; send the vehicle number and what you need. Our <a href=\"../pricing.html\">charges</a> are published before you commit to anything.",
 "Every one of those starts the same way: a vehicle number on WhatsApp. What each costs is on the <a href=\"../pricing.html\">charges page</a>, and we confirm it before doing the work rather than after.",
 "You do not need to visit us for any of it. Send the vehicle number, we tell you what the tag needs and what it costs &mdash; the <a href=\"../pricing.html\">charges</a> are published, not quoted on the spot.",
 "None of this requires a counter visit. Message the vehicle number and we work out the rest; see <a href=\"../pricing.html\">charges</a> for what each service costs before you agree to it.",
]

NOTICE = ('<div class="callout"><strong>We are not {full}.</strong> FASTagService.in is an independent '
          'facilitator. We are not affiliated with, endorsed by, or an official channel of {full}, NHAI, IHMCL '
          'or NPCI. We help you get a {issuer} issued, recharged, KYC-updated or replaced &mdash; the tag itself '
          'is issued by the bank, and anything that only the bank can do, we will tell you to take to the bank.</div>')


def faq_html(heading, qa):
    items = "\n".join(
        '                <div class="faq-item">\n'
        '                    <button class="faq-q" type="button">' + html.escape(q) +
        '<svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-chevron-down"/></svg></button>\n'
        '                    <div class="faq-a"><p>' + html.escape(a) + '</p></div>\n'
        '                </div>' for q, a in qa)
    return ('\n<section class="section" id="faq">\n    <div class="container">\n'
            '        <div class="section-head center"><span class="eyebrow">FAQ</span>'
            '<h2 class="section-title">' + heading + '</h2></div>\n'
            '        <div class="faq-list" style="max-width:820px;margin:0 auto">\n'
            + items + '\n        </div>\n    </div>\n</section>\n')


def faq_ld(qa):
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return ('    <script type="application/ld+json">\n    ' + json.dumps(ld, ensure_ascii=False)
            + '\n    </script>\n')


def service_ld(b):
    ld = {"@context": "https://schema.org", "@type": "Service",
          "name": "%s help — recharge, KYC and replacement" % b["issuer"],
          "serviceType": "FASTag recharge, KYC update, replacement and status check assistance",
          "provider": {"@type": "Organization", "@id": "https://fasttagservice.in/#organization",
                       "name": "FASTag Service", "url": "https://fasttagservice.in/",
                       "telephone": "+91-94521-81700"},
          "areaServed": {"@type": "Country", "name": "India"},
          "url": "https://fasttagservice.in/banks/%s" % b["slug"]}
    return ('    <script type="application/ld+json">\n    ' + json.dumps(ld, ensure_ascii=False)
            + '\n    </script>\n')


CARE_INDEX = 5


def _assign_banks():
    import collections as _c
    used = _c.Counter()
    chosen, used_prose = {}, _c.Counter()
    for i, b in enumerate(BANKS):
        order = sorted([q for q in range(len(FAQ_POOL)) if q != CARE_INDEX],
                       key=lambda q: (used[q], int(hashlib.sha1((b["slug"] + str(q)).encode()).hexdigest(), 16)))
        pick = tuple(sorted(order[:6]))
        for q in pick:
            used[q] += 1
        chosen[b["slug"]] = {"pool": pick,
                             "choosing": i % len(CHOOSING),
                             "lead": (i // len(CHOOSING)) % len(WE_DO_LEAD)}
    return chosen


DRAWS = _assign_banks()


out = pathlib.Path("banks"); out.mkdir(exist_ok=True)
SERVICES = [("New FASTag", "new-fastag"), ("Recharge", "fastag-recharge"),
            ("KYC update", "fastag-kyc-update"), ("Replacement", "fastag-replacement"),
            ("Status check", "fastag-status-check")]

for b in BANKS:
    f = dict(bank=b["bank"], full=b["full"], issuer=b["issuer"])
    dr = DRAWS[b["slug"]]
    qa = [(q.format(**f), a.format(**f)) for q, a in (FAQ_POOL[i] for i in dr["pool"])]
    # the customer-care question belongs on every bank page: it is the one with
    # a real safety angle, and it is what people search for
    care = FAQ_POOL[CARE_INDEX]
    if (care[0].format(**f), care[1].format(**f)) not in qa:
        qa.insert(1, (care[0].format(**f), care[1].format(**f)))

    title = "%s — Recharge, KYC & Replacement Help" % b["issuer"]
    if len(title) > 60:
        title = "%s — Recharge, KYC & Replacement" % b["bank"] + " FASTag"
    if len(title) > 60:
        title = "%s FASTag — Recharge, KYC, Replacement" % b["bank"]
    desc = ("Independent help with %s — recharge on any issuer, KYC update, replacement and status "
            "checks. WhatsApp %s." % (b["issuer"], PHONE_D))

    page = HEAD.format(
        title=html.escape(title), desc=html.escape(desc),
        canon="banks/%s.html" % b["slug"],
        breadcrumb=json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://fasttagservice.in/"},
             {"@type": "ListItem", "position": 2, "name": "Banks", "item": "https://fasttagservice.in/banks/"},
             {"@type": "ListItem", "position": 3, "name": b["issuer"],
              "item": "https://fasttagservice.in/banks/%s" % b["slug"]}]}, ensure_ascii=False),
        extra_ld=faq_ld(qa) + service_ld(b),
        crumb='<a href="../index.html">Home</a> / <a href="index.html">Banks</a> / %s' % html.escape(b["bank"]),
        h1="%s &mdash; recharge, KYC and replacement" % html.escape(b["issuer"]),
        lead=html.escape(b["lead"]),
        wa=WA, phone_d=PHONE_D)

    svc = "\n".join(
        '                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/>'
        '</svg> <a href="../services/%s.html"><strong>%s</strong></a> for your %s</li>' % (s, n, b["issuer"])
        for n, s in SERVICES)

    page += '''
<section class="section">
    <div class="container">
        <div class="prose" style="max-width:820px;margin:0 auto">
            %s

            <h2>What is actually different about a %s</h2>
            <p>%s</p>
            <p>%s</p>

            <h2>What we can do with a %s</h2>
            <ul class="ticks">
%s
            </ul>
            <p>%s</p>

            <h2>Choosing between issuers</h2>
            <p>%s</p>
            <p>See <a href="index.html">every issuer we handle</a>, or go straight to <a href="../services/new-fastag.html">getting a new tag issued</a>.</p>
        </div>
    </div>
</section>
''' % (NOTICE.format(**f), html.escape(b["issuer"]), b["body"], SECOND[b["slug"]], html.escape(b["issuer"]), svc,
       WE_DO_LEAD[dr["lead"]], CHOOSING[dr["choosing"]])

    page += faq_html("%s &mdash; common questions" % html.escape(b["issuer"]), qa)
    page += FOOT.format(wa=WA, phone_d=PHONE_D)
    (out / ("%s.html" % b["slug"])).write_text(page)

# ---------------- hub ----------------
HUB_QA = [
 ("Which bank's FASTag do you work with?",
  "All of them. We are issuer-agnostic: we recharge, update KYC on, check and replace tags from every NETC member "
  "bank, and we will issue a new one from whichever issuer actually suits you rather than whichever pays us most."),
 ("Does it matter which bank issues my FASTag?",
  "At the toll plaza, no. Every NETC tag is read identically on every NETC lane in India. What differs between "
  "issuers is the convenience of the recharge route and how their KYC process fits your documents."),
 ("Will you give me a bank's customer care number?",
  "No, deliberately. Support numbers change, and a wrong one is actively dangerous -- lookalike helplines exist "
  "specifically to collect card and OTP details from drivers in a hurry. Take it from the bank's own app, your "
  "passbook, or by typing their website address in yourself."),
 ("Can you move my FASTag from one bank to another?",
  "There is no transfer as such: you close the tag with the existing issuer and a new one is issued against the same "
  "RC. We can arrange the new tag and tell you honestly what is recoverable from the old one's deposit."),
]
cards = "\n".join(
 '            <div class="rcard"><div class="ic"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-bank"/></svg></div>'
 '<h3>%s</h3><p>%s</p><a href="%s.html">%s help <svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-arrow-right"/></svg></a></div>'
 % (html.escape(b["bank"]), html.escape(b["lead"][:118].rsplit(" ", 1)[0] + "…"), b["slug"], html.escape(b["bank"]))
 for b in BANKS)

hub = HEAD.format(
    title="FASTag by Bank — Recharge, KYC & Replacement Help",
    desc=("Independent help with FASTags from every NETC issuer — SBI, HDFC, ICICI, Axis, Kotak, IDFC FIRST, "
          "Bank of Baroda, Airtel and Paytm. Recharge, KYC and replacement."),
    canon="banks/index.html",
    breadcrumb=json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://fasttagservice.in/"},
        {"@type": "ListItem", "position": 2, "name": "Banks", "item": "https://fasttagservice.in/banks/"}]}),
    extra_ld=faq_ld(HUB_QA),
    crumb='<a href="../index.html">Home</a> / Banks',
    h1="FASTag help, whoever issued it",
    lead=("We work with every NETC member bank. Pick your issuer for the specifics, or just send us the vehicle "
          "number and we will work out who issued the tag ourselves."),
    wa=WA, phone_d=PHONE_D)
hub += '''
<section class="section">
    <div class="container">
        <div class="prose" style="max-width:820px;margin:0 auto">
            <div class="callout"><strong>We are not any of these banks.</strong> FASTagService.in is an independent FASTag facilitator, not affiliated with, endorsed by, or an official channel of any issuing bank, NHAI, IHMCL or NPCI. Bank names appear here only to describe whose tag we are helping you with.</div>
            <p>There is one thing worth knowing before you read any further: <strong>at the toll plaza, the issuer makes no difference whatsoever</strong>. Every NETC FASTag is read by the same readers on the same lanes, and the barrier does not know or care which bank issued the tag on your windscreen. What actually differs between issuers is how easily you can load the thing and whether your documents suit their KYC process.</p>
            <p>So the pages below are not a ranking. They cover what is genuinely specific to each issuer, and what to do when a tag from that issuer stops working.</p>
        </div>
    </div>
</section>

<section class="section" style="background:var(--bg-2)">
    <div class="container">
        <div class="section-head center"><span class="eyebrow">Issuers</span><h2 class="section-title">Pick your <span class="hl">FASTag issuer</span></h2></div>
        <div class="related">
''' + cards + '''
        </div>
        <p class="center" style="margin-top:26px"><a href="../services/new-fastag.html" class="btn btn-outline">Get a new FASTag</a> <a href="../services/fastag-recharge.html" class="btn btn-outline">Recharge any tag</a></p>
    </div>
</section>
'''
hub += faq_html("FASTag issuers &mdash; common questions", HUB_QA)
hub += FOOT.format(wa=WA, phone_d=PHONE_D)
(out / "index.html").write_text(hub)
print("banks hub + %d issuer pages generated" % len(BANKS))
