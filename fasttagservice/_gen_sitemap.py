#!/usr/bin/env python3
"""Build sitemap.xml from files on disk, using the clean URLs Pages actually serves.

lastmod is each page's real last content change, taken from git — not the build
date. A build-date stamp on every URL teaches Google to ignore the field, which
is the opposite of what it is for. Files with uncommitted edits are dated today,
because that is when they changed.

changefreq and priority are deliberately omitted: Google ignores both.
"""
import pathlib, datetime, subprocess, collections

TODAY = datetime.date.today().isoformat()
SKIP = {'404.html'}
ROOT = pathlib.Path('.')
PREFIX = 'fasttagservice/'          # path prefix git reports, relative to repo root


def clean(rel):
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    return '/' + rel[:-len('.html')]


def git(*args):
    try:
        r = subprocess.run(('git',) + args, capture_output=True, text=True, timeout=60)
        return r.stdout if r.returncode == 0 else ''
    except Exception:
        return ''


def last_changed():
    """{relpath: YYYY-MM-DD} — the commit date each file last actually changed in."""
    out = git('log', '--format=%cs', '--name-only', '--no-renames', '--', '.')
    dates, cur = {}, None
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        if len(line) == 10 and line[4] == '-' and line[7] == '-':
            cur = line
            continue
        rel = line[len(PREFIX):] if line.startswith(PREFIX) else line
        dates.setdefault(rel, cur)       # log is newest-first, so first win is latest
    return dates


committed = last_changed()
# Uncommitted edits (modified or untracked) changed today, whatever git history says.
dirty = {l.strip() for l in git('ls-files', '-m', '-o', '--exclude-standard').splitlines() if l.strip()}

urls, undated = [], 0
for f in sorted(ROOT.rglob('*.html')):
    rel = f.as_posix()
    # Hidden folders (.claude worktrees and the like) are not part of the site.
    if rel.startswith(('assets/', '.')) or rel in SKIP:
        continue
    if rel in dirty or rel not in committed:
        lastmod = TODAY
        undated += 1
    else:
        lastmod = committed[rel]
    urls.append((f'https://fasttagservice.in{clean(rel)}', lastmod))

urls.sort(key=lambda x: x[0])
out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
out += [f'    <url><loc>{l}</loc><lastmod>{m}</lastmod></url>' for l, m in urls]
out.append('</urlset>')
pathlib.Path('sitemap.xml').write_text('\n'.join(out) + '\n')

spread = collections.Counter(m for _, m in urls)
print(f'sitemap: {len(urls)} clean URLs, {len(spread)} distinct lastmod dates '
      f'({undated} dated today as uncommitted/new)')
for d, n in sorted(spread.items()):
    print(f'   {d}  {n}')
