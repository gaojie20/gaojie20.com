from pathlib import Path
import csv,math,statistics
from urllib.parse import urlsplit,unquote
import re
from playwright.sync_api import sync_playwright
p=Path('dist')
for f in p.glob('*.html'):
 for l in re.findall(r'(?:href|src)="([^"]+)"',f.read_text('utf8')):
  u=urlsplit(l)
  if not u.scheme and not u.netloc and u.path and not u.path.startswith('/'):
   assert (p/unquote(u.path)).exists(),(f,l)
for suffix in ('','-jobs','-vote'):
 file=Path('assets/files/hw05-m02e'+suffix+'.csv')
 assert (p/file).read_bytes()==(Path('public')/file).read_bytes()
r=list(csv.DictReader(open(p/'assets/files/hw05-m02e.csv')))
s=list(csv.DictReader(open(p/file)))
assert len(r)==15 and sum(int(x['completed']) for x in r)==6384
assert len(s)==1092 and sum(x['most_samples']=='undecided' for x in s)==11
assert sum(x['most_samples']==['ATTN_BLOCK_NNA','MUL_MAT_NNA','FFN_BLOCK_NNA'][i%3] for i,x in enumerate(s))==1079
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 page=b.new_page()
 for lang in ('','-en'):
  page.goto((p/('hw05-m02e'+lang+'.html')).absolute().as_uri())
  for w in [320,375,414,540,768,1024,1440]:
   page.set_viewport_size({'width':w,'height':900})
   page.evaluate('document.fonts.ready')
   assert page.evaluate('document.documentElement.scrollWidth')<=w,(lang,w)
   assert 'M02-E' in page.locator('.hwTopics a[aria-current]').inner_text()
   page.evaluate("var r=document.querySelector('#sampleE');r.value=249;r.dispatchEvent(new Event('input'));")
   assert page.inner_text('#idxE')=='#249'
   page.click('#skipE')
   assert page.inner_text('#idxE')!='#249'
  page.goto((p/('hw05'+lang+'.html')).absolute().as_uri())
  assert 'M02-E' in page.locator('.magLab .hero .eyebrow').first.inner_text()
 b.close()
print(len(list(p.glob('*.html'))),'pages, M02-E CSV, votes, chart, 14 viewports OK')
