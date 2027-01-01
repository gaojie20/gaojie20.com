from pathlib import Path
import json
from playwright.sync_api import sync_playwright
site='http://127.0.0.1:4818/'
metrics=json.loads(Path('src/engagement.json').read_text('utf8'))['posts']
files=json.loads(Path('src/media.json').read_text('utf8'))
del files['pages']
assert len(metrics)==105
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(accept_downloads=True,reduced_motion='reduce')
 p.set_default_timeout(3500)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
 for suf,w in [('',1440),('-en',390)]:
  p.set_viewport_size({'width':w,'height':900})
  p.goto(site+'archive'+suf+'.html')
  assert set(p.locator('.listPosts a').evaluate_all('aa=>aa.map(a=>a.dataset.id)'))==set(metrics)
  for cat in ['cpu','board','gpu','display','ssd','all']:
   p.click('[data-cat="'+cat+'"]')
   if cat!='all': assert p.locator('.listPosts a:visible').evaluate_all('(aa,k)=>aa.length>0&&aa.every(a=>a.dataset.tags.split(" ").includes(k))',cat)
  for i,key in enumerate(['likes','saves','comments']):
   p.select_option('#order',key)
   nums=p.locator('.listPosts a:visible').evaluate_all('(aa,i)=>aa.map(a=>Number(a.querySelectorAll(".stat")[i].dataset.num))',i)
   assert nums==sorted([float(x[i].replace('K',''))*(1000 if 'K' in x[i] else 1) for x in metrics.values()],reverse=True)[:12]
  p.fill('#term','missing---abcxyz')
  assert p.is_visible('.noMatches')
  p.click('.noMatches button')
  p.click('[data-cat="cpu"]')
  p.fill('#term','W790')
  p.select_option('#year','2023')
  assert p.locator('.listPosts a:visible').count()==2
  p.click('.switch:not([aria-current])')
  assert p.input_value('#term')=='W790' and p.locator('.listPosts a:visible').count()==2
  p.goto(site+'media'+suf+'.html')
  links=p.locator('.library a[download]')
  assert links.count()==len(files)==50
  for a in links.all():
   href=a.get_attribute('href')
   file=Path(href).name
   assert (Path('dist')/href).stat().st_size==files[file]
   if not suf:
    with p.expect_download() as d:a.click()
    assert Path(d.value.path()).read_bytes()==(Path('dist')/href).read_bytes()
  for btn in p.locator('.fileActions button').all():
   btn.click()
   assert p.locator('#lightbox img').evaluate('async img=>{await img.decode();return img.naturalWidth>0}')
   assert p.locator('#lightbox a').get_attribute('href').endswith('/'+btn.get_attribute('data-preview')+'.'+btn.get_attribute('data-ext'))
   p.keyboard.press('Escape')
  p.click('#manual .proof')
  for n in range(1,13):
   assert p.locator('#lightbox img').evaluate('async img=>{await img.decode();return img.src}').endswith('vi-'+str(n)+'.jpg')
   if n==2:p.screenshot(path='qa/site/pdf'+str(w)+'.jpg')
   p.keyboard.press('ArrowRight')
  p.keyboard.press('Escape')
  print('OK',w,flush=True)
 print('issues',errors)
 assert not errors
 b.close()
