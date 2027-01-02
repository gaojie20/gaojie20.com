"""Check generated sitemap independently of the Astro build."""
from datetime import date
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent / 'dist'
site = 'https://gaojie20.com/'
sm = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
xhtml = '{http://www.w3.org/1999/xhtml}'
assert 'Sitemap: ' + site + 'sitemap.xml' in (root/'robots.txt').read_text().splitlines()
tree = ET.parse(root/'sitemap.xml').getroot()
assert tree.tag == sm + 'urlset'
pages = {}
for item in tree:
    assert item.tag == sm + 'url'
    loc = item.findtext(sm+'loc')
    assert loc.startswith(site) and loc not in pages, loc
    modified = item.findtext(sm+'lastmod')
    if modified:
        date.fromisoformat(modified)
    links = item.findall(xhtml+'link')
    refs = {a.get('hreflang'):a.get('href') for a in links if a.get('rel') == 'alternate'}
    assert len(links) == 3 and set(refs) == {'zh-CN','en','x-default'}, loc
    assert refs['zh-CN'] == refs['x-default'] != refs['en'], loc
    pages[loc] = refs

expected = set()
for f in root.rglob('*.html'):
    if re.fullmatch(r'google[0-9a-f]+\.html|baidu_verify_codeva-[A-Za-z0-9]+\.html|404\.html|500\.html', f.name):
        continue
    head = f.read_text(encoding='utf8').split('</head>',1)[0]
    if re.search(r'<meta [^>]*name="(?:robots|googlebot)"[^>]*content="[^"]*\b(?:noindex|none)\b',head,re.I):
        continue
    loc = site + ('' if f.name == 'index.html' else f.relative_to(root).with_suffix('').as_posix())
    assert re.findall(r'<link rel="canonical" href="([^"]+)"', head) == [loc], f
    assert pages[loc] == dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"',head)), f
    assert all(pages[url] == pages[loc] for url in pages[loc].values()), f
    expected.add(loc)
assert expected and expected == pages.keys()
print(len(pages), 'canonical URLs with reciprocal alternates and robots.txt verified')
