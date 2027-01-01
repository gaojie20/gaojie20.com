from pathlib import Path
from playwright.sync_api import sync_playwright
import threading, http.server, functools, csv, sys, statistics, re
from urllib.parse import urlsplit
root=Path(sys.argv[1] if len(sys.argv)>1 else 'dist').resolve()
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
out=Path('qa/m02b')
out.mkdir(parents=True,exist_ok=True)
expected=(root/'assets/files/hw05-m02b.csv').read_bytes()
trials=list(csv.DictReader(expected.decode().splitlines()))
assert len(trials)==36
for path in root.glob('*.html'):
 s=path.read_text('utf8')
 for ref in re.findall('(?:href|src)="([^"]*)"',s):
  u=urlsplit(ref)
  if u.scheme or u.netloc or u.path.startswith('/'): continue
  x=root/(u.path or path.name)
  assert x.is_file(),(path,ref)
  if u.fragment and x.suffix=='.html':assert 'id="'+u.fragment+'"' in x.read_text('utf8'),(path,ref)
print(len(list(root.glob('*.html'))),'pages, links OK',flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(reduced_motion='reduce',accept_downloads=True)
 p.set_default_timeout(8000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',lambda r:errors.append((r.url,r.status)) if r.status>=400 else None)
 for suf in ('','-en'):
  p.goto(base+'hw05'+suf+'.html')
  assert p.locator('.primaryFacts dd').count()==7
  p.locator('.hwTopics a').nth(2).click()
  assert p.url.endswith('hw05-m02b'+suf+'.html')
  assert p.locator('.projects a[aria-current]').inner_text()=='CPU / GPU'
  assert p.locator('.hwTopics a[aria-current] b').inner_text().startswith('M02-B')
  assert p.locator('.platformChoice a[aria-current] b').inner_text()=='HW-05'
  p.evaluate('document.fonts.ready')
  for w in (1440,1024,840,768,390,320):
   p.set_viewport_size({'width':w,'height':920})
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(suf,w)
   if w in (1440,390,320):p.screenshot(path=out/f'm02b{suf}-{w}.jpg')
  for n in (128,512):
   p.locator(f'button[data-length="{n}"]').click()
   for k in ('tt','gen','total','cut'):
    p.locator(f'button[data-metric="{k}"]').click()
    graph=p.locator('[data-ranking]:visible')
    assert graph.count()==1 and graph.get_attribute('data-ranking')==str(n)+'-'+k
    vals=[]
    for group in sorted(set(x['config'] for x in trials)):
     rs=[x for x in trials if x['config']==group and int(x['input_tokens'])==n]
     nums=[{'tt':int(x['ttft_ns'])/1e9,'cut':int(x['to17_ns'])/1e9,'gen':64e9/int(x['decode_ns']),'total':(int(x['ttft_ns'])+int(x['decode_ns']))/1e9}[k] for x in rs]
     vals.append((statistics.median(nums),nums))
    vals.sort(reverse=k=='gen')
    assert graph.locator('strong').all_inner_texts()==[f'{v[0]:.2f}' for v in vals]
    for idx,row in enumerate(graph.locator('details').all()):
     row.locator('summary').click()
     assert [x.split()[0] for x in row.locator('.infRuns b').all_inner_texts()]==[f'{v:.2f}' for v in vals[idx][1]]
     assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    print(suf,n,k,'OK',flush=True)
  npu=list(csv.DictReader((root/'assets/files/hw05-m02b-npu.csv').read_text('utf8').splitlines()))
  for j,n in enumerate([1,128]):
   vals=[int(x['compute_ns'])/1e6 for x in npu if int(x['rows'])==n and x['warmup']=='0']
   assert len(vals)==11 and p.locator('#npu tbody tr').nth(j).locator('td').first.inner_text()==f'{statistics.median(vals):.2f}'
  with p.expect_download() as dn:p.locator('#npu a[download]').click()
  assert Path(dn.value.path()).read_bytes()==(root/'assets/files/hw05-m02b-npu.csv').read_bytes()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  with p.expect_download() as download:p.locator('.infHead a').click()
  assert Path(download.value.path()).read_bytes()==expected
  p.locator('.switch:not([aria-current])').click()
  assert p.url.endswith('hw05-m02b'+('' if suf else '-en')+'.html')
  p.goto(base+'notes'+suf+'.html')
  p.click('#find');p.fill('#query','UniAI')
  assert p.locator('.results a').first.get_attribute('href')=='./hw05-m02b'+suf+'.html'
  for page in ('hw05','notes','lab','rigs'):
   p.goto(base+page+suf+'.html')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(page,suf)
  assert p.locator('.rigpage').last.locator('dd').count()==3
 assert not errors,errors
 b.close()
server.shutdown()
print('M02-B passed')
