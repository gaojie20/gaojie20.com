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
for suffix in ('','-jobs'):
 file=Path('assets/files/hw05-m02d'+suffix+'.csv')
 assert (p/file).read_bytes()==(Path('public')/file).read_bytes()
r=list(csv.DictReader(open(p/'assets/files/hw05-m02d.csv')))
s=list(csv.DictReader(open(p/file)))
assert len(r)==45 and sum(int(x['completed']) for x in r)==20412
assert all(int(x['completed'])==84*(math.ceil((int(x['prefill'])-int(x['cached']))/64)+int(x['decode'])) for x in r)
ts=[tuple(int(x[k+'_us']) for k in 'ABC') for x in s if all(x[k+'_us'] for k in 'ABC')]
assert len(ts)==1421 and all(c>max(a,b) for a,b,c in ts)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 page=b.new_page()
 for lang in ('','-en'):
  page.goto((p/('hw05-m02d'+lang+'.html')).absolute().as_uri())
  assert page.locator('#trialD option').count()==45
  assert '⌈(P − C) / 64⌉' in page.inner_text('.jobsD article')
  for w in [320,375,414,540,768,1024,1440]:
   page.set_viewport_size({'width':w,'height':900})
   page.evaluate('document.fonts.ready')
   assert page.evaluate('document.documentElement.scrollWidth')<=w,(lang,w)
   assert 'M02-D' in page.locator('.hwTopics a[aria-current]').inner_text()
   page.select_option('#trialD',index=0)
   assert '168' in page.inner_text('#eqD')
   page.select_option('#trialD',index=39)
   assert '504' in page.inner_text('#eqD')
   page.select_option('#groupD',index=4)
   assert page.locator('#barsD rect').count()==84
  page.goto((p/('hw05'+lang+'.html')).absolute().as_uri())
  assert 'M02-D' in page.locator('.magLab .hero .eyebrow').first.inner_text()
 b.close()
print(len(list(p.glob('*.html'))),'pages, M02-D CSV, formula, chart, 14 viewports OK')
