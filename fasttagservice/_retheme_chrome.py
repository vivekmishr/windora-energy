#!/usr/bin/env python3
"""One-shot migration to the 2026-11 redesign's page chrome.

Every page (and the generator that writes it) gets:
  * Plus Jakarta Sans + Noto Sans Devanagari from Google Fonts in place of the
    self-hosted Poppins/Montserrat preloads and fonts.css;
  * theme-color #10202B, the redesign's navy;
  * the fixed Call / WhatsApp bar on phones in place of the floating WhatsApp
    button and the back-to-top button.
The homepage is rebuilt separately on the redesign's own markup and is skipped.
Safe to re-run: every replacement is a no-op once applied.
"""
import pathlib, re, sys

FONTS_NEW = ('    <link rel="preconnect" href="https://fonts.googleapis.com">\n'
             '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
             '    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&amp;family=Noto+Sans+Devanagari:wght@400;600;700&amp;display=swap">\n')
PRELOAD = re.compile(r'    <link rel="preload" href="/assets/fonts/[^"]+" as="font" type="font/woff2" crossorigin>\n')
FONTS_CSS = '    <link rel="stylesheet" href="/assets/css/fonts.css">\n'
THEME_OLD, THEME_NEW = '<meta name="theme-color" content="#FFFFFF">', '<meta name="theme-color" content="#10202B">'
FLOAT = re.compile(r'<a href="(https://wa\.me/[^"]*)" class="wa-float" aria-label="[^"]*"><svg class="svgi" aria-hidden="true"><use href="/assets/icons\.svg#i-whatsapp"/></svg></a>\n'
                   r'(?:<button class="to-top" id="toTop" aria-label="[^"]*"><svg class="svgi" aria-hidden="true"><use href="/assets/icons\.svg#i-arrow-up"/></svg></button>)?')

def mbar(href, hindi):
    call = 'कॉल करें' if hindi else 'Call'
    label = 'संपर्क' if hindi else 'Quick contact'
    return ('<div class="mbar" aria-label="' + label + '">\n'
            '  <a class="btn btn-ghost" href="tel:+919452181700"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-phone"/></svg> ' + call + '</a>\n'
            '  <a class="btn btn-wa" href="' + href + '" target="_blank" rel="noopener"><svg class="svgi" aria-hidden="true"><use href="/assets/icons.svg#i-whatsapp"/></svg> WhatsApp</a>\n'
            '</div>')

def convert(text, hindi):
    text = text.replace(THEME_OLD, THEME_NEW)
    if FONTS_CSS in text:
        text = PRELOAD.sub('', text).replace(FONTS_CSS, FONTS_NEW, 1)
    text = FLOAT.sub(lambda m: mbar(m.group(1), hindi), text)
    return text

changed = 0
files = [p for p in pathlib.Path('.').rglob('*.html') if not p.as_posix().startswith('.') and p.as_posix() != 'index.html']
files += [pathlib.Path(n) for n in ('_gen_city.py', '_gen_help.py', '_gen_hindi.py', '_gen_hub.py', '_gen_section_hubs.py')]
for f in files:
    old = f.read_text()
    hindi = '<html lang="hi">' in old or f.name == '_gen_hindi.py'
    new = convert(old, hindi)
    if new != old:
        f.write_text(new); changed += 1
left = [f.as_posix() for f in files if 'wa-float' in f.read_text() or 'fonts.css' in f.read_text()]
print(f'{changed} files updated; still carrying old chrome: {left or "none"}')
