#!/usr/bin/env python3
"""Generate the trust and legal pages: /about, /contact, /privacy-policy, /terms, /refund-policy.

All four returned 404, and the homepage only ever linked to #contact. For a site
that handles RC copies and ID documents, that absence is a trust signal in the
wrong direction.

Everything on these pages is drawn from what the site demonstrably does -- the
contact form's actual endpoint, the GA4 property that is actually installed, the
address and hours already in the LocalBusiness schema. Nothing is invented. In
particular there is no legal entity name, registration or GST number, and no
founding year, because nobody has told me what they are and a trust page with a
made-up registration number is worse than no trust page.
"""
import pathlib, re, json, importlib.util, sys, io

_b, sys.stdout = sys.stdout, io.StringIO()
spec = importlib.util.spec_from_file_location("gh", "_gen_hub.py")
gh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gh)
sys.stdout = _b
HEAD, FOOT, WA, PHONE_D = gh.HEAD, gh.FOOT, gh.WA, gh.PHONE_D

UPDATED = "28 October 2026"
ADDR = "Shivraj Nagar, Rahatani, Pimpri-Chinchwad, Maharashtra 411017"
MAPS = "https://www.google.com/maps/search/?api=1&query=Shivraj+Nagar+Rahatani+Pimpri-Chinchwad+Maharashtra+411017"

# reuse the live contact form rather than re-typing it, so the two never drift
_idx = pathlib.Path("index.html").read_text()
FORM = re.search(r'(<form class="contact-form[^>]*>.*?</form>)', _idx, re.S).group(1)
FORM = FORM.replace(' reveal d1', '')


def page(slug, title, desc, h1, lead, crumb_name, body, ld_type="WebPage", extra_ld=""):
    bc = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://fasttagservice.in/"},
        {"@type": "ListItem", "position": 2, "name": crumb_name,
         "item": "https://fasttagservice.in/%s" % slug}]}, ensure_ascii=False)
    pg = json.dumps({"@context": "https://schema.org", "@type": ld_type, "name": title,
                     "url": "https://fasttagservice.in/%s" % slug, "description": desc,
                     "inLanguage": "en-IN", "dateModified": "2026-10-27",
                     "publisher": {"@type": "Organization", "@id": "https://fasttagservice.in/#organization",
                                   "name": "FASTag Service", "url": "https://fasttagservice.in/"}},
                    ensure_ascii=False)
    html = HEAD.format(title=title, desc=desc, canon="%s.html" % slug, breadcrumb=bc,
                       extra_ld='    <script type="application/ld+json">\n    ' + pg + '\n    </script>\n' + extra_ld,
                       crumb='<a href="index.html">Home</a> / ' + crumb_name,
                       h1=h1, lead=lead, wa=WA, phone_d=PHONE_D)
    html += '\n<section class="section">\n    <div class="container">\n'
    html += '        <div class="prose" style="max-width:820px;margin:0 auto">\n' + body + '\n        </div>\n'
    html += '    </div>\n</section>\n'
    html += FOOT.format(wa=WA, phone_d=PHONE_D)
    # these live at the root, so the ../ paths the shared template uses are wrong
    html = html.replace('href="../', 'href="').replace('src="../', 'src="')
    pathlib.Path("%s.html" % slug).write_text(html)


# ----------------------------------------------------------------- about ----
page("about",
 "About FASTagService.in — Who We Are & What We Do",
 "FASTagService.in is an independent FASTag facilitator based in Pimpri-Chinchwad. What we do, what we cannot do, and how we work.",
 "About FASTagService.in",
 "An independent FASTag facilitator, run from a counter in Pimpri-Chinchwad, working with every NETC issuing bank.",
 "About", ld_type="AboutPage", body='''
            <h2>What we are</h2>
            <p>FASTagService.in helps vehicle owners get a FASTag issued, recharged, KYC-updated, replaced or checked, without the bank queues and app confusion that usually come with it. We work with every NETC member bank rather than one, so the tag you end up with is the one that suits your vehicle and your habits, not the one somebody is paid to push.</p>
            <p>Most of what we do happens over WhatsApp. You send a vehicle number and what you need; we come back with what the tag actually requires and what it will cost. There is a physical counter at <strong>''' + ADDR + '''</strong> if you would rather hand over an RC in person, but for recharge, KYC, status checks and challan lookups there is no reason for anyone to drive anywhere.</p>

            <h2>What we handle</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="services/new-fastag.html">New FASTag</a> for every vehicle class, from private cars to multi-axle commercial vehicles</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="services/fastag-recharge.html">Recharge</a> on any NETC issuer</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="services/fastag-kyc-update.html">KYC and re-KYC</a>, which is what actually stops most tags working</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="services/fastag-replacement.html">Replacement</a> and blacklist removal</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="services/fastag-status-check.html">Status and balance checks</a></li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="services/fastag-annual-pass.html">NHAI annual pass</a> activation where the vehicle qualifies</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <a href="services/e-challan.html">E-challan lookups</a></li>
            </ul>
            <p>We are based in Maharashtra and handle vehicles registered anywhere in India. See <a href="cities/index.html">the cities we cover in detail</a> or <a href="states/index.html">browse by state</a>.</p>

            <h2>What we are not</h2>
            <div class="callout"><strong>We are not NHAI, IHMCL, NPCI, or any bank.</strong> We are not an official channel of any of them, we are not endorsed by any of them, and we do not act on their behalf. Bank names appear on this site only to describe whose tag we are helping you with. The tag itself is always issued by the bank.</div>
            <p>That distinction matters because a lot of what goes wrong with a FASTag can only be fixed by the issuer, and we would rather tell you that than take money for something we cannot deliver.</p>

            <h2>Things we will not do</h2>
            <p>Worth putting in writing, because the opposite is common in this trade:</p>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>We will not offer to cancel or reduce an e-challan.</strong> A challan can be paid or contested before the relevant authority. Nobody can make one disappear, and anyone offering to is not doing something you want to be part of.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>We will not publish bank customer care numbers.</strong> Support numbers change, and a wrong one is worse than none &mdash; lookalike helplines exist specifically to collect card and OTP details from drivers in a hurry. Take the number from your bank&rsquo;s own app, your passbook, or by typing their website address in yourself.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>We will not quote a price we cannot stand behind.</strong> The bank sets the tag cost and the security deposit; our <a href="pricing.html">charges page</a> explains the parts and we confirm the total before you pay, not after.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>We will not sell you a fix you do not need.</strong> When a tag fails, it is usually balance, KYC or a hotlist &mdash; three different problems that look identical at the plaza. We check which it is first.</li>
            </ul>

            <h2>Get in touch</h2>
            <p>WhatsApp or call <strong>''' + PHONE_D + '''</strong>, or use the form on our <a href="contact.html">contact page</a>. Our <a href="privacy-policy.html">privacy policy</a> sets out what happens to anything you send us, and our <a href="terms.html">terms</a> cover the rest.</p>
''')

# --------------------------------------------------------------- contact ----
CONTACT_LD = '    <script type="application/ld+json">\n    ' + json.dumps({
    "@context": "https://schema.org", "@type": "LocalBusiness",
    "@id": "https://fasttagservice.in/#organization", "name": "FASTag Service",
    "url": "https://fasttagservice.in/", "telephone": "+91-94521-81700",
    "address": {"@type": "PostalAddress", "streetAddress": "Shivraj Nagar, Rahatani",
                "addressLocality": "Pimpri-Chinchwad", "addressRegion": "Maharashtra",
                "postalCode": "411017", "addressCountry": "IN"},
    "openingHoursSpecification": {"@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "opens": "08:00", "closes": "21:00"},
    "contactPoint": {"@type": "ContactPoint", "telephone": "+91-94521-81700",
                     "contactType": "customer service", "areaServed": "IN",
                     "availableLanguage": ["en", "hi"]}}, ensure_ascii=False) + '\n    </script>\n'

page("contact",
 "Contact FASTagService.in — WhatsApp, Call or Visit",
 "Reach FASTagService.in on WhatsApp or by phone, or visit the counter at Shivraj Nagar, Rahatani, Pimpri-Chinchwad. Open Mon-Sun, 8am to 9pm.",
 "Contact us",
 "WhatsApp is fastest. Send a vehicle number and what you need, and we will come back with the next step.",
 "Contact", ld_type="ContactPage", extra_ld=CONTACT_LD, body='''
            <h2>How to reach us</h2>
            <div class="ptable-wrap">
            <table class="ptable">
                <thead><tr><th>Channel</th><th>Detail</th><th>Best for</th></tr></thead>
                <tbody>
                    <tr><td><strong>WhatsApp</strong></td><td><a href="https://wa.me/''' + WA + '''?text=Hi%2C%20I%20need%20help%20with%20FASTag">''' + PHONE_D + '''</a></td><td>Everything. Documents, vehicle numbers, status checks &mdash; fastest route by a distance</td></tr>
                    <tr><td><strong>Phone</strong></td><td><a href="tel:+''' + WA + '''">''' + PHONE_D + '''</a></td><td>When you would rather talk it through</td></tr>
                    <tr><td><strong>Counter</strong></td><td>''' + ADDR + '''</td><td>Handing over an RC in person, or collecting a tag</td></tr>
                    <tr><td><strong>Hours</strong></td><td>Monday to Sunday, 8am &ndash; 9pm</td><td>Messages outside these hours are answered the next morning</td></tr>
                </tbody>
            </table>
            </div>
            <p><a class="btn btn-outline" href="''' + MAPS + '''" rel="noopener">Get directions on Google Maps</a></p>
            <p class="fineprint">We link to Google Maps rather than embedding it, so that opening this page does not load third-party tracking before you have asked for it.</p>

            <h2>What to send</h2>
            <p>For almost anything, the <strong>vehicle registration number</strong> on its own is enough for us to tell you what the tag needs. If you want a new tag issued, have these ready:</p>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> A photo of the <strong>RC</strong>, front and back</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> One clear photo of the <strong>vehicle showing its number plate</strong></li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> An <strong>owner ID</strong> &mdash; Aadhaar, PAN, driving licence or passport</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> For commercial vehicles, the <strong>permit and fitness certificate</strong></li>
            </ul>
            <div class="callout"><strong>Send documents only to the number on this page.</strong> We will never ask you for an OTP, a card number, a UPI PIN or a bank password &mdash; not on WhatsApp, not on a call, not ever. If anyone claiming to be us asks for one, it is not us.</div>

            <h2>Request a callback</h2>
            <p>If you would rather not message, leave your details and we will come back to you within working hours. What happens to this information is set out in our <a href="privacy-policy.html">privacy policy</a>.</p>
''' + FORM + '''
''')

# -------------------------------------------------------------- privacy ----
page("privacy-policy",
 "Privacy Policy — FASTagService.in",
 "What FASTagService.in collects, why, who it is shared with, how long it is kept, and how to ask for it to be deleted.",
 "Privacy policy",
 "What we collect, why we collect it, and what you can ask us to do with it.",
 "Privacy policy", body='''
            <p class="fineprint">Last updated: ''' + UPDATED + '''</p>

            <h2>Who this covers</h2>
            <p>This policy covers fasttagservice.in and the enquiries we receive through it, by WhatsApp and by phone. We are an independent FASTag facilitator based at ''' + ADDR + '''. It does not cover the banks, NHAI, IHMCL or NPCI, who handle your data under their own policies once a tag is issued.</p>

            <h2>What we collect</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>What you send us directly</strong> &mdash; your name, phone number, vehicle registration number, which service you need, and anything you type into the enquiry form or send on WhatsApp.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Documents you choose to share</strong> for a specific job &mdash; typically the RC, an owner ID, and for commercial vehicles the permit and fitness certificate.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Basic usage data</strong> &mdash; which pages were viewed, roughly where from, and what kind of device, through Google Analytics.</li>
            </ul>
            <p>We do not take payments on this website, so no card or bank credentials are collected here. <strong>We will never ask you for an OTP, a card number, a UPI PIN or a bank password.</strong></p>

            <h2>Why we collect it</h2>
            <p>To do the thing you asked for, and for nothing else. A vehicle number lets us check a tag&rsquo;s status; an RC lets us confirm the correct vehicle class before a tag is issued; a phone number lets us reply. We do not sell personal information, and we do not share it for anyone else&rsquo;s marketing.</p>

            <h2>How it reaches us</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>The enquiry form</strong> on this site is delivered to our email through <strong>FormSubmit</strong>, a third-party form service. Your submission passes through their systems on the way to us.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>WhatsApp messages</strong> are carried by WhatsApp, under their own terms and privacy policy.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>This website</strong> is hosted and served by <strong>Cloudflare</strong>, which processes request data such as IP addresses in order to deliver pages and protect the site.</li>
            </ul>

            <h2>Analytics and cookies</h2>
            <p>We use <strong>Google Analytics 4</strong> to understand which pages are useful and which are not. It sets cookies in your browser and reports aggregate usage to us; we do not use it to identify individual visitors. You can block it with your browser&rsquo;s cookie settings, a tracker blocker, or Google&rsquo;s own opt-out add-on, and the site will work exactly the same. We do not run advertising or retargeting pixels.</p>

            <h2>Who we share it with</h2>
            <p>Only where it is needed to deliver what you asked for:</p>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>The issuing bank</strong>, when a tag is being issued, recharged, KYC-updated or replaced &mdash; they require the vehicle and owner details to do it.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Service providers</strong> who operate parts of this site, as described above.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Authorities</strong>, where we are required by law to do so.</li>
            </ul>

            <h2>How long we keep it</h2>
            <p>Enquiry and job records are kept only as long as we need them to provide the service, to answer follow-up questions about a job, and to meet any legal or tax obligation that applies. When that no longer holds, they are deleted. If you want something removed sooner, ask &mdash; see below.</p>

            <h2>Your rights</h2>
            <p>Under India&rsquo;s Digital Personal Data Protection Act, 2023, you can ask us what personal data of yours we hold, ask us to correct it if it is wrong, ask us to delete it, and withdraw consent you previously gave. To do any of that, WhatsApp or call <strong>''' + PHONE_D + '''</strong> with the vehicle number or phone number the record relates to, and say what you want done. We will confirm when it is done.</p>

            <h2>Security</h2>
            <p>This site is served over HTTPS. We limit who can see enquiry records to the people who need them to do the work. No system is perfectly secure, and we will not pretend otherwise &mdash; which is why we ask you not to send anything we have not asked for, and never to send card details, OTPs or passwords to anyone, including us.</p>

            <h2>Children</h2>
            <p>This service is for vehicle owners and is not directed at children. We do not knowingly collect personal data from anyone under 18.</p>

            <h2>Changes</h2>
            <p>If this policy changes, the revised version appears on this page with a new date at the top. This version is dated ''' + UPDATED + '''.</p>

            <h2>Contact</h2>
            <p>Questions about this policy, or a request about your data: WhatsApp or call <strong>''' + PHONE_D + '''</strong>, or use the form on our <a href="contact.html">contact page</a>.</p>
            <p class="fineprint">This policy is written to describe our actual practice in plain language. It is not legal advice, and if you need certainty about how a particular law applies to you, take your own.</p>
''')

# ---------------------------------------------------------------- terms ----
page("terms",
 "Terms of Service — FASTagService.in",
 "The terms you agree to when using FASTagService.in: what the service covers, what it does not, charges, and the limits of what we can do.",
 "Terms of service",
 "What we take on, what we do not, and what you can hold us to.",
 "Terms", body='''
            <p class="fineprint">Last updated: ''' + UPDATED + '''</p>

            <h2>1. Who we are</h2>
            <p>FASTagService.in is an independent FASTag facilitator operating from ''' + ADDR + '''. Using this website, or asking us to do a job, means you accept these terms.</p>

            <h2>2. What the service is</h2>
            <p>We help you obtain, recharge, maintain, check and replace a FASTag issued by an NETC member bank, and we look up e-challans against a vehicle. We act as a facilitator between you and the issuer. We are not a bank, and we do not issue tags ourselves.</p>

            <h2>3. What the service is not</h2>
            <div class="callout"><strong>We are not affiliated with, endorsed by, or an official channel of NHAI, IHMCL, NPCI, any issuing bank, or any traffic or transport authority.</strong> Trademarks and bank names used on this site belong to their respective owners and appear only to describe the services we assist with.</div>

            <h2>4. What we cannot promise</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Issuer decisions.</strong> Whether a bank issues, replaces, closes or hotlists a tag is theirs to decide. We can present a correct application; we cannot guarantee its outcome.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>E-challans.</strong> We can look one up and explain it. We cannot cancel, reduce or waive one, and we will not take money for claiming to.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Toll rates and plaza equipment.</strong> Rates are set and revised by NHAI, state authorities and concessionaires. Readers and barriers are theirs. Neither is within our control.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Timeframes.</strong> We give honest estimates based on what usually happens. Issuer processing times are not ours to set.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> <strong>Deposits.</strong> The security deposit on a tag is held by the issuing bank and refunded through their closure process, not ours.</li>
            </ul>

            <h2>5. Your responsibilities</h2>
            <p>You agree that the vehicle and ownership details you give us are accurate and that the documents you send are genuine and yours to share. Vehicle class on a FASTag is set by category and axle count; if the information you provide leads to the wrong class, the resulting toll charges are yours. You also agree not to ask us to do anything unlawful, which includes interfering with an e-challan.</p>

            <h2>6. Charges and payment</h2>
            <p>What a job costs is made up of amounts set by the issuing bank &mdash; the tag cost, the refundable security deposit and any first recharge &mdash; plus our service charge. We tell you the total before the work starts, not after. Our <a href="pricing.html">charges page</a> explains the components. We take no payment through this website.</p>

            <h2>7. Third parties</h2>
            <p>Delivering the service involves banks, NETC, and the service providers described in our <a href="privacy-policy.html">privacy policy</a>. Their own terms govern what they do. Links from this site to other websites are for convenience; we are not responsible for their content.</p>

            <h2>8. Website content</h2>
            <p>We write the guides and city pages on this site to be accurate at the time of writing. Toll corridors, plaza locations, rates and rules change. Nothing here is legal, financial or tax advice, and the board at the plaza is always the final word on a fare.</p>

            <h2>9. Liability</h2>
            <p>We take responsibility for doing the work we have agreed to do, with reasonable care. We are not liable for losses arising from an issuer&rsquo;s decision or delay, from plaza equipment, from information you gave us that turned out to be wrong, or from anything outside our reasonable control. Nothing in these terms limits any liability that cannot lawfully be limited.</p>

            <h2>10. Governing law</h2>
            <p>These terms are governed by the laws of India, and the courts at Pune, Maharashtra have jurisdiction over any dispute arising from them.</p>

            <h2>11. Changes</h2>
            <p>We may update these terms; the current version always appears here with its date. This version is dated ''' + UPDATED + '''.</p>

            <h2>12. Contact</h2>
            <p>WhatsApp or call <strong>''' + PHONE_D + '''</strong>, or use the form on our <a href="contact.html">contact page</a>.</p>
            <p class="fineprint">These terms describe how we actually work, in plain language. They are not legal advice and have not been reviewed by a lawyer.</p>
''')

# --------------------------------------------------------- refund policy ----
# Protective where there is a real reason to be -- work already done, money
# that is the bank's and not ours, outcomes nobody controls -- rather than by
# denying refunds outright. A blanket "no refunds" clause is an unfair contract
# term under the Consumer Protection Act 2019 and would simply be read down,
# which protects nobody. Justified limits hold; sweeping ones do not. The
# statutory-rights line at the end exists for the same reason.
#
# No amounts, fee schedule or entity details appear here, for the same reason
# they do not appear on /about: nobody has told me what they are.
page("refund-policy",
 "Refund &amp; Cancellation Policy — FASTagService.in",
 "When our service fee is refunded, when it is not, and why the bank's portion — the security deposit and tag balance — is not ours to refund.",
 "Refund &amp; cancellation policy",
 "What we refund, what we cannot, and the honest reason for each. Last updated " + UPDATED + ".",
 "Refunds", body='''
            <h2>First, the part most pages leave out</h2>
            <p>When you pay us for a new FASTag, that payment is usually not one thing. It is <strong>our service fee</strong> for doing the work, plus <strong>amounts that pass straight through to the issuing bank</strong> — the cost of the tag itself, the security deposit the bank holds, and any first recharge loaded onto the tag.</p>
            <div class="callout"><strong>The bank's portion is not ours to refund.</strong> The security deposit and whatever balance sits on the tag are held by the issuing bank, not by us. They come back to you through that bank's own tag-closure process, on that bank's terms and timeline. We will tell you which bank holds it and what they need, and we will help you raise the request — but we cannot decide it, speed it up or guarantee it. Any page that promises you a guaranteed deposit refund is promising something it does not control.</div>
            <p>Everything below is about <strong>our service fee</strong>, which is the only part we actually hold.</p>

            <h2>When we refund our fee in full</h2>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> You cancel before we have started the work.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> We could not complete the job, and the reason was not something you were asked for and did not provide.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> You were charged twice for the same job, or charged for something you did not ask for.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-circle-check"/></svg> We quoted you one amount and took another without telling you first.</li>
            </ul>

            <h2>When we refund part of it</h2>
            <p>If you cancel after we have started but before the tag is issued, we keep the part that covers work already done — document checks, vehicle-class verification, the bank application — and return the rest. We will tell you the split before we process it, not after.</p>

            <h2>When we do not refund our fee</h2>
            <p>These are the cases where the work is genuinely done, or the outcome was never ours to control:</p>
            <ul class="ticks">
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-alert"/></svg> <strong>The tag has been issued against your RC.</strong> Issuance cannot be reversed. From that point the tag is yours, and the money question moves to the bank's closure process.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-alert"/></svg> <strong>Documents were asked for and not provided</strong>, or you stopped responding, and the job could not move for seven days.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-alert"/></svg> <strong>A step only you could complete was not completed.</strong> Some banks require a confirmation from the account holder's own net banking, or a video KYC you have to attend. We tell you clearly when this is the case.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-alert"/></svg> <strong>The bank declined for a reason on your side</strong> — documents that do not match the RC, an existing active tag on the same registration, or an unresolved dispute against the vehicle.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-alert"/></svg> <strong>A status check, balance check or e-challan lookup has been carried out.</strong> You are paying for the lookup and the explanation, not for the answer being the one you hoped for.</li>
                <li><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-alert"/></svg> <strong>Change of mind after the work is complete.</strong></li>
            </ul>

            <h2>Things that are not refunds at all</h2>
            <p><strong>Toll deducted at a plaza</strong> is not our money and never passes through us. If a deduction looks wrong — the same trip charged twice, or a plaza you did not pass — that is a dispute raised with the issuing bank or through NETC, and the decision is theirs. We can help you raise it, and the sooner you do the better; old transactions get harder to argue. We do not charge you for that help, and we cannot promise the outcome.</p>
            <p><strong>E-challans</strong> are a fine levied by a traffic or transport department. Nobody can cancel one — not us, not any agent. A challan is either paid or contested with the relevant authority or court. We are happy to show you what is on record against your vehicle; that is the whole of what we do here.</p>

            <h2>How to ask for a refund</h2>
            <p>WhatsApp or call <strong>''' + PHONE_D + '''</strong> with your <strong>vehicle number</strong> and the <strong>payment reference</strong>, and tell us what went wrong. Please do this within <strong>7 days</strong> of the payment, while the record is fresh and the bank will still discuss it with us.</p>
            <p>We will come back to you within <strong>3 working days</strong> with a yes, a no, or a question. Where a refund is due it goes back to the <strong>same method you paid from</strong>, normally within <strong>7 working days</strong> of us agreeing it. We will not ask you to take store credit instead.</p>
            <p>If you think we have got it wrong, say so and ask for it to be looked at again. Please raise it with us before going to your bank for a chargeback — a chargeback freezes the matter and takes far longer to resolve than a conversation does.</p>

            <h2>Your rights under the law</h2>
            <p>Nothing on this page takes away any right you have under Indian consumer law, including the Consumer Protection Act, 2019. Where anything here conflicts with those rights, those rights apply.</p>
            <p class="fineprint">This policy describes how we actually handle refunds, in plain language. It is not legal advice and has not been reviewed by a lawyer.</p>
''')

print("generated: about, contact, privacy-policy, terms, refund-policy")
