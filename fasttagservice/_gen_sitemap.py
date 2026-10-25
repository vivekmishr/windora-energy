#!/usr/bin/env python3
"""Build sitemap.xml from files on disk, using the clean URLs Pages actually serves."""
import pathlib, datetime
TODAY = datetime.date.today().isoformat()
SKIP = {'404.html'}
def clean(rel):
    if rel == 'index.html': return '/'
    if rel.endswith('/index.html'): return '/' + rel[:-len('index.html')]
    return '/' + rel[:-len('.html')]
# Priority service areas — crawled and refreshed ahead of the long tail.
PRIORITY = {
    'pune.html',
    'cities/fastag-noida.html',
    'cities/fastag-greater-noida.html',
    'cities/fastag-delhi.html',
    'cities/fastag-ayodhya.html',
    'cities/fastag-ambedkar-nagar.html',
    'states/fastag-uttar-pradesh.html',
    'states/fastag-maharashtra.html',
}
def prio(rel):
    if rel == 'index.html': return '1.0','weekly'
    if rel in PRIORITY: return '0.9','weekly'
    if rel.startswith('services/'): return '0.9','monthly'
    if rel in ('cities/index.html','states/index.html','pricing.html'): return '0.8','weekly'
    if rel.startswith('tools/'): return '0.8','monthly'
    if rel.startswith(('states/','cities/')): return '0.7','monthly'
    if rel.startswith('blog/'): return '0.6','monthly'
    return '0.7','monthly'
urls=[]
for f in sorted(pathlib.Path('.').rglob('*.html')):
    rel=f.as_posix()
    if rel.startswith('assets/') or rel in SKIP: continue
    p,cf=prio(rel)
    urls.append((f'https://fasttagservice.in{clean(rel)}',p,cf))
urls.sort(key=lambda x:(-float(x[1]), x[0]))
out=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
out+=[f'    <url><loc>{l}</loc><lastmod>{TODAY}</lastmod><changefreq>{c}</changefreq><priority>{p}</priority></url>' for l,p,c in urls]
out.append('</urlset>')
pathlib.Path('sitemap.xml').write_text('\n'.join(out)+'\n')
print(f'sitemap: {len(urls)} clean URLs, lastmod {TODAY}')
