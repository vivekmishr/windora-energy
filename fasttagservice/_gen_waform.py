#!/usr/bin/env python3
"""Give every contact form a WhatsApp fallback.

FormSubmit answers success:true whether or not the destination address has been
confirmed, so the site was showing visitors a thank-you screen for enquiries
that were never delivered -- silent on both ends. Email was also the only path
an enquiry could take, so any FormSubmit outage lost the lead with no trace.

Each form now hands the same details to WhatsApp: a button on the thank-you
state, and one revealed in place when the POST fails. main.js fills the href
from the live field values at submit time.

Idempotent: both insertions are keyed on their element ids.
"""
import pathlib, re

WA_SVG = '<svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg>'

NOTE = '''                    <p class="form-note">Your details come straight to us — we'll reply within working hours. In a hurry? Call or WhatsApp +91 94521 81700.</p>'''
NOTE_NEW = NOTE + '''
                    <a href="https://wa.me/919452181700" class="btn btn-wa" id="formWaFail" target="_blank" rel="noopener" hidden style="width:100%;margin-top:10px">''' + WA_SVG + ''' Send it on WhatsApp instead</a>'''

DONE = '''                    <p class="sub">Your request has reached us. We'll be in touch on the phone number you shared, shortly.</p>
                </div>'''
DONE_NEW = '''                    <p class="sub">Your request has reached us. We'll be in touch on the phone number you shared, shortly.</p>
                    <a href="https://wa.me/919452181700" class="btn btn-wa" id="formWa" target="_blank" rel="noopener">''' + WA_SVG + ''' Send it on WhatsApp too</a>
                    <p class="fineprint" style="margin-top:10px">One tap and the same details reach us instantly — worth doing if it is urgent.</p>
                </div>'''

pages = sorted(p for p in pathlib.Path('.').rglob('*.html') if 'formsubmit.co' in p.read_text())
done = skipped = 0
for p in pages:
    s = src = p.read_text()
    if 'id="formWaFail"' not in s:
        if s.count(NOTE) != 1:
            print("  no form-note in", p); continue
        s = s.replace(NOTE, NOTE_NEW)
    if 'id="formWa"' not in s:
        if s.count(DONE) != 1:
            print("  no form-done in", p); continue
        s = s.replace(DONE, DONE_NEW)
    if s != src:
        p.write_text(s); done += 1
    else:
        skipped += 1
print("whatsapp fallback on %d forms (%d already had it, %d pages carry a form)"
      % (done, skipped, len(pages)))
