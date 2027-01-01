from playwright.sync_api import sync_playwright
from pathlib import Path
import json
base="http://127.0.0.1:4818/"
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome")
 p=b.new_page(reduced_motion="reduce")
 p.set_default_timeout(4500)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 for slug,n in [('index',10),('en',10),('qwen',5),('qwen-en',5)]:
  for width in [1440,390]:
   p.set_viewport_size({'width':width,'height':920})
   p.goto(base+slug+'.html')
   p.evaluate("document.fonts.ready")
   assert p.locator('.study:not([id^=study-review-])').count()==n
   assert p.locator('.milestone:visible').count()==4
   assert p.locator('footer a.mail').get_attribute('href')=='mailto:gaojie20@gmail.com'
   p.locator('.lead .line').click()
   if n==10:
    p.click('.showPlan')
    assert p.locator('.milestone:visible').count()==12
    assert p.evaluate('document.documentElement.scrollWidth===innerWidth')
    p.click('.showPlan')
   p.screenshot(path=f'qa/site/{slug}-plan{width}.jpg')
   p.locator('.lead .hot').click()
   p.screenshot(path=f'qa/site/{slug}-study{width}.jpg')
   p.click('#reverse')
   assert p.locator('.study').first.get_attribute('id')==('study-build' if n==10 else 'study-q35')
   p.click('#reverse')
   if n==10:
    p.locator('#study-direct').evaluate('el=>el.open=true')
    chart=p.locator('#study-direct .directChart')
    assert chart.locator('.directRow').count()==5
    for option in ['p95_s','round1_s','round2_s','short_s','crossover_s','long_s','append_first_s','setup_s','all_requests_s','mean_s','common45_s']:
     chart.locator('select').select_option(option)
     values=list(map(float,chart.locator('.directRow:visible strong').all_inner_texts()))
     assert len(values)==(5 if option in ('common45_s','round1_s','setup_s') else 4)
     assert values==sorted(values) and min(values)>0
    p.locator('.study').evaluate_all("els=>els.forEach(el=>el.open=el.id==='study-direct')")
   p.locator('.study[open] sup a').first.click()
   assert p.locator('.reference li:target').count()==1
   p.locator('.study[open] .briefEnd a').first.click()
   assert p.locator('.solo sup a').count()==p.locator('.reference li').count()
   assert p.locator('.solo .briefEnd a').last.get_attribute('href').startswith('mailto:gaojie20@gmail.com?subject=')
   p.locator('.switch:not([aria-current])').click()
   assert p.is_visible('.solo')
   if n==10:
    p.locator('.directGrid summary').click()
    assert p.locator('.directGrid tbody tr').count()==26
    assert p.locator('.directGrid .fast').count()>=26
    assert p.evaluate('document.documentElement.scrollWidth===innerWidth')
   print(slug,width,'OK',flush=True)
 for s in ['hw04','hw04-en','rigs','rigs-en']:
  p.goto(base+s+'.html')
  assert p.locator('img[src*="4090-fe"]').count()==(3 if s.startswith('hw04') else 1)
  assert p.locator('img[src$="dual-4090-fe.svg"]').count()==1
  assert p.locator('img[src*="dual.svg"]').count()==0
 print(errors)
 assert not errors
 b.close()
