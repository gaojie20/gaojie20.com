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
for suffix in ('','-trace'):
 file=Path('assets/files/hw05-m02c'+suffix+'.csv')
 assert (p/file).read_bytes()==(Path('public')/file).read_bytes()
r=list(csv.DictReader(open(p/'assets/files/hw05-m02c.csv')))
s=list(csv.DictReader(open(p/file)))
assert len(r)==10 and len(s)==449 and sum(int(x['completed']) for x in r)==7392 and math.gcd(*(int(x['completed']) for x in r))==84
assert statistics.median(int(x['first_ms']) for x in r[1:])==822
m=[x for x in s if 23.03<=float(x['elapsed_s'])<=27.55]
assert len(m)==52 and int(m[-1]['completed'])-int(m[0]['completed'])==1465
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 page=b.new_page()
 for lang in ('','-en'):
  page.goto((p/('hw05-m02c'+lang+'.html')).absolute().as_uri())
  for w in [320,375,414,540,768,1024,1440]:
   page.set_viewport_size({'width':w,'height':900})
   page.evaluate('document.fonts.ready')
   assert page.evaluate('document.documentElement.scrollWidth')<=w,(lang,w)
   assert page.locator('.phoneTopics a[aria-current]').inner_text()=='NPU'
   assert page.locator('.hwTopics a[aria-current] b').inner_text()=='M02-C'
   page.select_option('#edgecase',index=0)
   assert page.inner_text('#msC')=='22,602 ms'
   page.select_option('#edgecase',index=7)
   assert page.inner_text('#jobC')=='1,932'
 b.close()
print(len(list(p.glob('*.html'))),'pages, M02-C CSV, trace, selector, 14 viewports OK')
