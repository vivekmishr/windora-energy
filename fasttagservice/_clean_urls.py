#!/usr/bin/env python3
"""Rewrite every internal .html URL to the clean URL Cloudflare Pages actually serves.

Pages 308-redirects /foo.html -> /foo and /dir/index.html -> /dir/. Leaving .html in
canonicals, og:url, JSON-LD and internal links means Google crawls redirects instead of
final URLs. This normalises them. Idempotent - safe to re-run after every generate.
"""
import re, pathlib, sys

ROOT = pathlib.Path('.')
HTML = [p for p in ROOT.rglob('*.html') if not p.as_posix().startswith('assets/')]
EXISTS = {p.as_posix() for p in HTML}

def clean(relpath: str) -> str:
    """repo-relative file path -> clean site URL"""
    if relpath == 'index.html':
        return '/'
    if relpath.endswith('/index.html'):
        return '/' + relpath[:-len('index.html')]
    return '/' + relpath[:-len('.html')]

problems, rewrites = [], 0

# --- pass 1: relative internal links ---
link_re = re.compile(r'href="(?!https?://|//|mailto:|tel:|#)([^"]+?\.html)(#[^"]*)?"')
for p in HTML:
    src = p.read_text(); out = src
    def sub(m):
        global rewrites
        href, frag = m.group(1), m.group(2) or ''
        target = (p.parent / href).resolve().relative_to(ROOT.resolve()).as_posix()
        if target not in EXISTS:
            problems.append(f"{p.as_posix()} -> {href} (missing)")
            return m.group(0)
        rewrites += 1
        return f'href="{clean(target)}{frag}"'
    out = link_re.sub(sub, out)

    # --- pass 2: absolute self-URLs (canonical, og:url, JSON-LD item/url) ---
    def sub_abs(m):
        global rewrites
        path, frag = m.group(1), m.group(2) or ''
        if path not in EXISTS:
            problems.append(f"{p.as_posix()} -> absolute {path} (missing)")
            return m.group(0)
        rewrites += 1
        return f'https://fasttagservice.in{clean(path)}{frag}'
    out = re.sub(r'https://fasttagservice\.in/([^"\s<]+?\.html)(#[^"\s<]*)?', sub_abs, out)

    if out != src:
        p.write_text(out)

print(f"rewritten URLs: {rewrites}")
print(f"problems: {len(problems)}")
for x in problems[:15]:
    print("   ", x)
sys.exit(1 if problems else 0)
