"""Verify the built pages, published trial files and screenshots using Chrome."""
import csv, functools, hashlib, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

if not __debug__:
    raise SystemExit('Run without -O')
root = Path(__file__).resolve().parents[2] / 'site/dist'
out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
slug = 'hw05-m03a-v021'
assets = root / 'assets' / slug
files = root / 'assets/files'
data = json.loads((files / (slug+'.json')).read_text('utf8'))
hashes = data['png_sha256']
assert len(hashes) == 79
assert {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in assets.glob('*.png')} == hashes
assert not set(hashes.values()).intersection(data['withheld_sha256'].values())
assert data['records'] == [json.loads(s) for s in (files / (slug+'.jsonl')).read_text('utf8').splitlines()]
with (files / (slug+'.csv')).open(encoding='utf8',newline='') as f:
    rows = list(csv.DictReader(f))
with (files / (slug+'-extra.csv')).open(encoding='utf8',newline='') as f:
    extra = list(csv.DictReader(f))
assert len(rows) == len(data['records']) == 66 and len(extra) == 8
assert len([r for r in rows if r['recaptured']=='True']) == len(data['repeats']) == 4
by_key = {(r['case'],r['route']):r for r in data['records']}
for r in rows:
    record = by_key[r['case'],r['route']]
    assert all(record[k]==r[k] for k in record.keys() & r.keys()), r['case']
    assert r['image'] in hashes
assert [sum(r['pass']=='True' for r in rows if r['route']==k) for k in ('cpu','guard','ref')] == [14,21,7]

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

server = http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
host = f'http://127.0.0.1:{server.server_port}/'
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    page = browser.new_page(reduced_motion='reduce')
    page.set_default_timeout(4000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append(r.url) if r.status>=400 and r.url.startswith(host) else None)
    page.route('https://**',lambda route:route.abort())
    loc = page.locator
    for lang in ('','-en'):
        name = slug+lang+'.html'
        for src in ('hw05','hw05-m03a','lab'):
            assert './'+name in (root/(src+lang+'.html')).read_text('utf8'),src
        page.goto(host+'hw05'+lang+'.html')
        assert loc('.hero .actions a').first.get_attribute('href')=='./'+name
        page.goto(host+name+'#case-T06')
        assert loc('.gcase:visible').get_attribute('data-card')=='T06'
        assert loc('.gfull tbody tr').count()==22
        assert loc('.gretake').count()==4
        photos = loc('[data-photo] img').evaluate_all('els=>els.map(e=>e.getAttribute("src").split("/").pop())')
        assert len(photos)==80 and set(photos)==set(hashes)|{'routes'+lang+'.svg'}
        loc('[data-photo] img').evaluate_all("""imgs=>Promise.all(imgs.map(el=>{
            el.loading='eager';
            return el.decode().then(()=>{if(!el.naturalWidth)throw new Error(el.src)});
        }))""")
        assert loc('.gdownloads [download]').count()==4
        for href in loc('.gdownloads a').evaluate_all('els=>els.map(e=>e.href)'):
            assert page.request.get(href).body()==(files/href.rsplit('/',1)[1]).read_bytes()
        for width,height in [(1360,920),(390,844),(320,760),(768,960)]:
            page.set_viewport_size({'width':width,'height':height})
            loc('[data-filter="all"]').evaluate('el=>el.click()')
            loc('[data-choice=X04]').evaluate('el=>el.click()')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(lang,width)
            if width in (1360,390):
                page.evaluate('window.scrollTo(0,0)')
                page.evaluate('document.fonts.ready')
                page.screenshot(path=out/f'hero{lang}{width}.png')
                loc('.gcase:visible').evaluate("e=>e.scrollIntoView({block:'start'})")
                page.screenshot(path=out/f'case{lang}{width}.png')
                if width==1360:
                    loc('.magAppschematic').screenshot(path=out/f'arch{lang}.png')
            for key,n in [('fix',7),('json',6),('exact',6),('trans',10),('new',10),('all',22)]:
                loc(f'[data-filter={key}]').click()
                assert loc('[data-choice]:visible').count()==n
                assert loc('[data-card]:visible').count()==1
            loc('[data-choice=X04]').click()
            loc('[data-step="1"]').click()
            loc('[data-step="-1"]').click()
            assert loc('#case-X04').is_visible()
            loc('#case-X04 [data-photo]').first.click()
            page.keyboard.press('ArrowRight')
            assert loc('dialog[open] img').get_attribute('src').endswith('guard-X04.png')
            assert loc('dialog[open]').evaluate('d=>d.scrollWidth<=d.clientWidth'),(lang,width,'dialog')
            page.keyboard.press('Escape')
            loc('.gs dialog').wait_for(state='hidden')
            if width in (390,1360):
                actual = loc('[data-choice]').evaluate_all("""links=>links.flatMap(a=>{
                  a.click();
                  const c=document.querySelector('[data-card]:not([hidden])');
                  return [...c.querySelectorAll('.gengine')].map(e=>[
                    c.dataset.card,e.classList[1],e.querySelector('pre').textContent,
                    e.querySelector('.graw pre')?.textContent||null,e.querySelector('img').src.split('/').pop(),
                    !e.querySelector('.wrong'),document.documentElement.scrollWidth<=innerWidth]);
                })""")
                expected = [[r['case'],r['route'],r['final'],r['raw'] if r['raw']!=r['final'] else None,
                             r['image'],r['pass']=='True',True] for r in rows]
                assert len(actual)==66 and sorted(actual)==sorted(expected),[x for x in actual if x not in expected][:2]
            print(lang or 'zh',width,'OK',flush=True)
        loc('#extra-U4 summary').click()
        for key in ('#extra-U4','#shots','#architecture'):
            loc(key+' [data-photo]').first.click()
            loc('.gs dialog [data-close]').click()
    browser.close()
server.shutdown()
assert not errors,errors
print('Verified 66 answers, 8 additional runs, 79 PNGs and both languages.')
