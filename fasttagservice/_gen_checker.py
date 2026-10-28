#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inject the vehicle-number -> WhatsApp checker into the high-intent pages.

There is no open API for FASTag status: the data sits inside NPCI's NETC
switch and reaching it means being an NPCI-certified member (RTGS account with
RBI, sandbox, UAT, the lot). The resellers who do have access charge per call
and gate it behind a contract.

So this is not a lookup. It is a correctly-formatted hand-off: the visitor
types a registration number, we validate the shape of it in the browser, and
we open WhatsApp with the message already written. No request is made from
this site, which means we never hold anyone else's vehicle data -- the number
only travels inside the message the visitor chooses to send.

That matters beyond cost. An open server-side checker would have us
processing third parties' registration data at scale, which is exactly what
/help/gaadi-number-se-fastag-kaise-check-kare promises we do not do.

Idempotent: the block lives between HTML markers and is replaced wholesale.
"""
import pathlib, re

WA = "919452181700"
START, END = "<!-- vcheck:start -->", "<!-- vcheck:end -->"

# per language: heading, sub, placeholder, button, error, WhatsApp message, note
L = {
 "en": dict(
   h="Check your FASTag status",
   sub="Type your vehicle number. We will open WhatsApp with it filled in — one tap and we check the tag with the issuer.",
   ph="MH 12 AB 1234", btn="Check on WhatsApp",
   err="That does not look like a vehicle number. Try it like MH12AB1234.",
   msg="Hi, please check the FASTag status for {v}",
   note="We never ask for your bank password, OTP or card details — anyone who does is a fraud. "
        "Nothing is submitted to this website: the number only goes into the WhatsApp message you send."),
 "hi-Latn": dict(
   h="Apna FASTag status check kijiye",
   sub="Gaadi number likhiye. WhatsApp message tayaar milega — ek tap aur hum issuer se tag ka status dekh lenge.",
   ph="MH 12 AB 1234", btn="WhatsApp par check kijiye",
   err="Ye gaadi number theek nahi lag raha. Aise likhiye: MH12AB1234",
   msg="Hi, meri gaadi {v} ka FASTag status check kar dijiye",
   note="Hum kabhi bank ka password, OTP ya card ki details nahi maangte — jo maange, wo thug hai. "
        "Is website par kuch submit nahi hota: number sirf aapke bheje hue WhatsApp message me jata hai."),
 "hi": dict(
   h="अपना फास्टैग स्टेटस चेक कीजिए",
   sub="गाड़ी नंबर लिखिए। WhatsApp का मैसेज तैयार मिलेगा — एक टैप, और हम बैंक से टैग का स्टेटस देख लेंगे।",
   ph="MH 12 AB 1234", btn="WhatsApp पर चेक कीजिए",
   err="यह गाड़ी नंबर सही नहीं लग रहा। ऐसे लिखिए: MH12AB1234",
   msg="नमस्ते, मेरी गाड़ी {v} का फास्टैग स्टेटस चेक कर दीजिए",
   note="हम कभी बैंक का पासवर्ड, OTP या कार्ड की जानकारी नहीं माँगते — जो माँगे, वह ठग है। "
        "इस वेबसाइट पर कुछ भी सबमिट नहीं होता: नंबर सिर्फ़ आपके भेजे हुए WhatsApp मैसेज में जाता है।"),
}


def block(lang, bg):
    t = L[lang]
    shade = ' style="background:var(--bg-2)"' if bg else ""
    return (START + '\n'
      '<section class="section section-sm" id="check"' + shade + '>\n'
      '    <div class="container">\n'
      '        <form class="vchk" data-wa="' + WA + '" data-msg="' + t["msg"] + '" data-err="' + t["err"] + '" novalidate>\n'
      '            <h2>' + t["h"] + '</h2>\n'
      '            <p class="vchk-sub">' + t["sub"] + '</p>\n'
      '            <div class="vchk-row">\n'
      '                <input type="text" name="vrn" autocomplete="off" spellcheck="false" maxlength="15"\n'
      '                       placeholder="' + t["ph"] + '" aria-label="' + t["h"] + '">\n'
      '                <button type="submit" class="btn btn-wa"><svg class="svgi" aria-hidden="true">'
      '<use href="/assets/icons.svg#i-whatsapp"/></svg> ' + t["btn"] + '</button>\n'
      '            </div>\n'
      '            <p class="vchk-err" role="alert" hidden></p>\n'
      '            <p class="vchk-note">' + t["note"] + '</p>\n'
      '        </form>\n'
      '    </div>\n'
      '</section>\n' + END)


# page -> (language, shaded background, anchor the block is inserted AFTER)
PAGES = {
 "index.html":                                     ("en", True,  "</div>\n</div>\n\n<!-- SERVICES -->"),
 "services/fastag-status-check.html":              ("en", True,  "</header>"),
 "services/fastag-recharge.html":                  ("en", True,  "</header>"),
 "services/fastag-replacement.html":               ("en", True,  "</header>"),
 "services/fastag-kyc-update.html":                ("en", True,  "</header>"),
 "help/index.html":                                ("hi-Latn", True, "</header>"),
 "help/gaadi-number-se-fastag-kaise-check-kare.html": ("hi-Latn", True, "</header>"),
 "help/fastag-balance-kaise-check-kare.html":      ("hi-Latn", True, "</header>"),
 "help/fastag-blacklist-kaise-hataye.html":        ("hi-Latn", True, "</header>"),
 "help/fastag-recharge-kaise-kare.html":           ("hi-Latn", True, "</header>"),
 "help/fastag-kyc-kaise-kare.html":                ("hi-Latn", True, "</header>"),
 "hi/index.html":                                  ("hi", True,  "</header>"),
 "hi/fastag-recharge.html":                        ("hi", True,  "</header>"),
 "hi/fastag-kyc.html":                             ("hi", True,  "</header>"),
 "hi/fastag-badalna.html":                         ("hi", True,  "</header>"),
}

done = replaced = 0
for rel, (lang, bg, anchor) in PAGES.items():
    p = pathlib.Path(rel)
    if not p.exists():
        print("  missing:", rel); continue
    s = p.read_text()
    b = block(lang, bg)

    if START in s:                       # replace in place
        s = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: b, s, flags=re.S)
        replaced += 1
    else:
        if s.count(anchor) < 1:
            print("  no anchor in", rel); continue
        i = s.index(anchor) + len(anchor)
        s = s[:i] + "\n\n" + b + "\n" + s[i:]
        done += 1
    p.write_text(s)

print("checker injected on %d pages, refreshed on %d" % (done, replaced))
