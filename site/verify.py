from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
d=Path('qa')
d.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(reduced_motion='reduce',accept_downloads=True)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',lambda r:errors.append(str(r.status)+' '+r.url) if r.status>=400 else None)
 for page in ['index','en']:
  for w,h in [(1440,960),(390,844),(1280,800),(768,1024),(320,740),(1024,768),(935,850),(1920,1080)]:
   p.set_viewport_size({'width':w,'height':h})
   p.goto('http://127.0.0.1:4818/'+page+'.html')
   p.evaluate('document.fonts.ready')
   p.evaluate("""async()=>{await Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode()}))}""")
   print(page,w,p.evaluate('''()=>[document.documentElement.scrollWidth-innerWidth,document.querySelector('h1').scrollWidth-document.querySelector('h1').offsetWidth,document.querySelector('.metrics').getBoundingClientRect().bottom]'''),flush=True)
   if w in [1440,390]:
    p.screenshot(path=d/f'{page}{w}.png')
    p.screenshot(path=d/f'{page}{w}full.jpg',quality=92,full_page=True)
   if 'quick' in sys.argv and w==390:break
  if 'quick' in sys.argv:continue
  p.set_viewport_size({'width':1250,'height':800})
  p.set_default_timeout(4000)
  p.click('.zoom')
  assert p.is_visible('#big')
  p.keyboard.press('Escape')
  p.click('#find');p.fill('#query','4090')
  assert p.locator('.results a').count()>=2
  p.keyboard.press('Escape')
  p.click('#find')
  p.select_option('#kind','old')
  assert p.locator('.results a').count()==105
  p.fill('#query','2015')
  assert p.locator('.results a').count()==4
  p.keyboard.press('Escape')
  suf='-en' if page=='en' else ''
  def goto(id):p.goto('http://127.0.0.1:4818/'+id+suf+'.html',wait_until='domcontentloaded')
  assert p.locator('#reports a[href="./005'+suf+'.html"]').count()
  for i in range(4):
   p.click(f'[data-chart="{i}"]')
   if i<2:assert p.locator('.barline').count()==5
   else:
    p.focus('.graphRange');p.keyboard.press('End')
    assert '60.253' in p.inner_text('#interval')
   with p.expect_download() as dp:p.click('#download')
   dl=dp.value
   assert Path(dl.path()).read_bytes()==(Path('..')/dl.suggested_filename).read_bytes()
  p.set_viewport_size({'width':390,'height':844})
  p.click('#hamburger')
  p.click('.switch:not([aria-current])')
  assert ('en.html' in p.url)==(page=='index')
  assert p.locator('[data-chart="3"]').get_attribute('aria-pressed')=='true'
  p.click('#hamburger')
  p.click('nav a[data-id="rigs"]')
  assert '/rigs' in p.url
  goto('notes')
  p.click('[data-topic="DeepSeek"]')
  assert p.locator('[data-model]:visible').count()==4
  p.locator('[data-model]:visible').first.click()
  assert '/005' in p.url
  p.click('.tocToggle')
  p.click('.contents a[href="#resources"]')
  assert p.url.endswith('#resources')
  p.click('[data-n="128"]')
  out=p.inner_text('[data-plot="threshold"] .readout')
  assert '2.447' in out and '2.415' in out,out
  p.locator('[data-plot="estimate"] input').press('ArrowLeft')
  out=p.inner_text('[data-plot="estimate"] .readout')
  assert '54.401' in out and '127' in out,out
  goto('hw03')
  assert p.locator('[data-enlarge]').count()==17
  p.locator('[data-enlarge]').first.click()
  p.keyboard.press('ArrowRight')
  assert '2 / 17' in p.inner_text('.photoViewer')
  p.keyboard.press('Escape')
  goto('archive')
  p.fill('#term','2015')
  assert p.locator('#old .entry:visible').count()==4
  p.fill('#term','')
  p.click('[data-next]')
  assert '2 / 9' in p.inner_text('.pager')
  goto('lab')
  p.fill('#filter','Qwen')
  assert p.locator('#rows tr').count()==12
  p.fill('#filter','')
  p.select_option('#series','Q4-MTP')
  p.locator('#rows button').first.click()
  assert p.is_visible('#record')
  p.keyboard.press('Escape')
  with p.expect_download() as dp:p.click('#export')
  lines=Path(dp.value.path()).read_text('utf8').splitlines()
  assert len(lines)==1+int(p.inner_text('#hits').split(' /')[0].replace(',',''))
  assert all(r.startswith('Q4-MTP,') for r in lines[1:])
  goto('media')
  p.click('button[data-preview="stacked-reverse"][data-ext="svg"]')
  assert p.is_visible('#lightbox')
  with p.expect_download() as dp:p.click('#lightbox a[download]')
  assert dp.value.suggested_filename=='stacked-reverse.svg'
  p.keyboard.press('Escape')
  p.click('.manualFrame .proof')
  p.keyboard.press('ArrowRight')
  assert '2 / 12' in p.inner_text('.bookPages')
  p.keyboard.press('Escape')
  p.goto((Path('dist')/(page+'.html')).resolve().as_uri())
  assert p.locator('.barline').count()==5
 print('errors',errors)
 assert not errors
 b.close()
