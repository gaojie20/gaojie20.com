from pathlib import Path
from playwright.sync_api import sync_playwright
import re,sys,collections,json
from urllib.parse import urlparse
root=Path('dist')
d=Path('qa/site');d.mkdir(parents=True,exist_ok=True)
quick='quick' in sys.argv
issues=[]
pages=list(sorted(p.stem for p in root.glob('*.html')))
for page in pages:
 content=(root/(page+'.html')).read_text('utf8')
 for ref in re.findall('(?:href|src)="([^"]*)"', content):
  if ref.startswith(('https://','data:','mailto:')):continue
  u=urlparse(ref)
  f=root/(u.path or page+'.html')
  if not f.is_file():issues.append((page,ref,'missing'));continue
  if u.fragment and f.suffix=='.html' and 'id="'+u.fragment+'"' not in f.read_text('utf8'):issues.append((page,ref,'anchor'))
print('links',len(issues),issues[:8],flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(reduced_motion='reduce')
 p.set_default_timeout(4200)
 p.on('pageerror',lambda e:issues.append((p.url,str(e))))
 p.on('response',lambda r:issues.append((r.url,r.status)) if r.status>=400 else None)
 for page in (['005','lab-en','notes','media','hw03'] if quick else pages):
  p.set_viewport_size({'width':1440,'height':900})
  p.goto('http://127.0.0.1:4818/'+page+'.html',wait_until='domcontentloaded')
  p.evaluate('document.fonts.ready')
  if p.locator('[data-plot]:empty').count():issues.append((page,'empty chart'))
  if page=='en' or '-en' in page:
   cn=re.findall(r'[\u4e00-\u9fff]+',p.locator('body').inner_text().replace('中\n/',''))
   if cn:issues.append((page,'Chinese',cn[:5]))
  for w in ([1440,390] if quick else [1440,1024,768,390,320]):
   p.set_viewport_size({'width':w,'height':900 if w>=760 else 844})
   overflow=p.evaluate('document.documentElement.scrollWidth-innerWidth')
   if overflow:issues.append((page,w,overflow))
   if w in (1440,390):
    p.screenshot(path=d/(page+str(w)+'.jpg'),quality=90)
  if not quick:
   p.set_viewport_size({'width':1240,'height':840})
   p.click('#find')
   p.fill('#query','DeepSeek')
   if p.locator('.results a').count()<4:issues.append((page,'search results'))
   p.keyboard.press('Escape')
   other=p.locator('.switch:not([aria-current])').get_attribute('href')
   if page not in ('en','index') and other!='./'+(page[:-3] if page.endswith('-en') else page+'-en')+'.html':issues.append(('language',page,other))
   p.evaluate("""()=>{document.querySelectorAll('details').forEach(d=>d.open=true)}""")
   for i in range(p.locator('[data-plot]').count()):
    g=p.locator('[data-plot]').nth(i)
    for k in range(g.locator('[data-tab]').count()):
     g.locator('[data-tab]').nth(k).click()
    if g.locator('input').count():
     g.locator('input').press('End')
     if page.startswith('005') or page.startswith('lab'):g.screenshot(path=d/(page+g.get_attribute('data-plot')+'.jpg'))
  print(page,'ok',flush=True)
 print('issues',len(issues),issues[:35],flush=True)
 b.close()
 assert not issues
