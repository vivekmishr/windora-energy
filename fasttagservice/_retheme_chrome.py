#!/usr/bin/env python3
"""One-shot migration to the 2026-11 redesign's page chrome.

Every page (and the generator that writes it) gets:
  * self-hosted Plus Jakarta Sans + Noto Sans Devanagari (assets/css/fonts.css,
    variable woff2 in assets/fonts/) in place of the Google Fonts link, with
    the Latin file preloaded everywhere and the Devanagari file on Hindi pages;
  * theme-color #10202B, the redesign's navy;
  * the fixed Call / WhatsApp bar on phones in place of the floating WhatsApp
    button and the back-to-top button.
The homepage is rebuilt separately on the redesign's own markup; only its fonts
are touched here.
Safe to re-run: every replacement is a no-op once applied.
"""
import pathlib, re, sys

FONTS_GOOGLE = ('    <link rel="preconnect" href="https://fonts.googleapis.com">\n'
                '    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&amp;family=Noto+Sans+Devanagari:wght@400;600;700&amp;display=swap">\n')
PRELOAD_LATIN = '    <link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
PRELOAD_DEVA = '    <link rel="preload" href="/assets/fonts/noto-sans-devanagari.woff2" as="font" type="font/woff2" crossorigin>\n'
FONTS_CSS = '    <link rel="stylesheet" href="/assets/css/fonts.css">\n'
def fonts_local(hindi):
    return PRELOAD_LATIN + (PRELOAD_DEVA if hindi else '') + FONTS_CSS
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
    text = text.replace(FONTS_GOOGLE, fonts_local(hindi), 1)
    text = FLOAT.sub(lambda m: mbar(m.group(1), hindi), text)
    return text

changed = 0
files = [p for p in pathlib.Path('.').rglob('*.html') if not p.as_posix().startswith('.')]
files += [pathlib.Path(n) for n in ('_gen_city.py', '_gen_help.py', '_gen_hindi.py', '_gen_hub.py', '_gen_section_hubs.py')]
for f in files:
    old = f.read_text()
    hindi = '<html lang="hi">' in old or f.name == '_gen_hindi.py'
    new = convert(old, hindi)
    if new != old:
        f.write_text(new); changed += 1
left = [f.as_posix() for f in files if 'wa-float' in f.read_text() or 'fonts.googleapis' in f.read_text()]
print(f'{changed} files updated; still carrying old chrome: {left or "none"}')
