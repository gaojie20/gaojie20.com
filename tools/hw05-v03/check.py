"""Verify the built pages, published trial files and screenshots using Chrome."""
import csv, functools, hashlib, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

if not __debug__:
    raise SystemExit('Run without -O')
root = Path(__file__).resolve().parents[2] / 'site/dist'
out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
slug = 'hw05-m03a-v03'
assets = root / 'assets' / slug
files = root / 'assets/files'
data = json.loads((files / (slug+'.json')).read_text('utf8'))
hashes = data['png_sha256']
assert len(hashes) == 133
assert {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in assets.glob('*.png')} == hashes
assert data['records']==[json.loads(s) for s in (files/(slug+'.jsonl')).read_text('utf8').splitlines()]
with (files/(slug+'.csv')).open(encoding='utf8',newline='') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==132
assert [sum(r['passed']=='True' for r in rows if r['case'].startswith('B') and r['route']==k) for k in ('v021','sem3','ref')]==[15,15,13]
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
    page.set_default_timeout(9000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append(r.url) if r.status>=400 and r.url.startswith(host) else None)
    page.route('https://**',lambda route:route.abort())
    loc = page.locator
    for lang in ('','-en'):
        name = slug+lang+'.html'
        for src in ('hw05','hw05-m03a-v021','lab'):
            assert './'+name in (root/(src+lang+'.html')).read_text('utf8'),src
        page.goto(host+'hw05'+lang+'.html')
        assert loc('.hero .actions a').first.get_attribute('href')=='./'+name
        page.goto(host+'hw05-m03a-v021'+lang+'.html#case-T03')
        assert loc('#case-T03').is_visible()
        loc('[data-choice=X04]').click()
        loc('#case-X04 [data-photo]').first.click()
        page.keyboard.press('ArrowRight')
        assert loc('.gs dialog img').get_attribute('src').endswith('guard-X04.png')
        loc('.gs dialog [data-close]').click()
        page.goto(host+name+'#case-T06')
        assert loc('.gcase:visible').get_attribute('data-card')=='T06'
        assert loc('.gfull tbody tr').count()==44
        assert loc('.averdict').count()==132
        assert loc('.gprompt small a').count()==18
        assert loc('.aprobe').count()==8
        assert loc('.runStamp:not([data-session=live])').count()==40
        assert loc('#followup tbody tr').count()==3
        assert loc('#case-U4 .graw').count()==2
        assert all(score in loc('#results').inner_text() for score in ['39 / 44','41 / 44','23 / 44'])
        assert all(r.strip() for r in loc('.averdict').all_text_contents())
        loc('.aballot summary').click()
        assert loc('.aballot details[open] p').count()==2
        loc('.aballot .gquick').click()
        assert loc('#case-B14').is_visible()
        photos = loc('[data-photo] img').evaluate_all('els=>els.map(e=>e.getAttribute("src").split("/").pop())')
        assert len(photos)==138 and set(photos)==set(hashes)|{'routes'+lang+'.svg'}
        loc('[data-photo] img').evaluate_all("""imgs=>Promise.all(imgs.map(el=>{
            el.loading='eager';
            return el.decode().then(()=>{if(!el.naturalWidth)throw new Error(el.src)});
        }))""")
        assert loc('.gdownloads [download]').count()==7
        for href in loc('.gdownloads a').evaluate_all('els=>els.map(e=>e.href)'):
            assert page.request.get(href).body()==(files/href.rsplit('/',1)[1]).read_bytes()
        for width,height in [(1360,920),(390,844),(320,760),(768,960)]:
            page.set_viewport_size({'width':width,'height':height})
            loc('[data-filter="all"]').evaluate('el=>el.click()')
            loc('[data-choice=U3]').evaluate('el=>el.click()')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(lang,width)
            if width in (1360,390):
                page.evaluate('window.scrollTo(0,0)')
                page.evaluate('document.fonts.ready')
                page.screenshot(path=out/f'hero{lang}{width}.png')
                loc('#followup').evaluate("e=>e.scrollIntoView({block:'start'})")
                page.screenshot(path=out/f'follow{lang}{width}.png')
                loc('[data-choice=U4]').evaluate('el=>el.click()')
                loc('.gcase:visible').evaluate("e=>e.scrollIntoView({block:'start'})")
                page.screenshot(path=out/f'case{lang}{width}.png')
                loc('.aballot').screenshot(path=out/f'blind{lang}{width}.png')
                if width==1360:
                    loc('.magAppschematic').screenshot(path=out/f'arch{lang}.png')
            for key,n in [('blind',18),('priority',6),('extra',20),('change',3),('miss',3),('all',44)]:
                loc(f'[data-filter={key}]').click()
                assert loc('[data-choice]:visible').count()==n
                assert loc('[data-card]:visible').count()==1
            loc('[data-choice=X04]').click()
            loc('[data-step="1"]').click()
            loc('[data-step="-1"]').click()
            assert loc('#case-X04').is_visible()
            loc('#case-X04 [data-photo]').first.click()
            page.keyboard.press('ArrowRight')
            assert loc('dialog[open] img').get_attribute('src').endswith('sem3-X04.png')
            assert loc('dialog[open]').evaluate('d=>d.scrollWidth<=d.clientWidth'),(lang,width,'dialog')
            page.keyboard.press('Escape')
            loc('.gs dialog').wait_for(state='hidden')
            if width in (390,1360):
                actual = loc('[data-choice]').evaluate_all("""links=>links.flatMap(a=>{
                  a.click();
                  const c=document.querySelector('[data-card]:not([hidden])');
                  return [...c.querySelectorAll('[data-route]')].map(e=>[
                    c.dataset.card,e.dataset.route,e.querySelector('pre').textContent,
                    e.querySelector('.graw pre')?.textContent||null,e.querySelector('img').src.split('/').pop(),
                    !e.querySelector('.wrong'),document.documentElement.scrollWidth<=innerWidth]);
                })""")
                expected = [[r['case'],r['route'],r['final'] or ('Held for manual review' if lang else '未放行 · 需要人工复核'),r['raw'] if r['raw']!=r['final'] else None,
                             r['screenshot'],r['passed']=='True',True] for r in rows]
                assert len(actual)==132 and sorted(actual)==sorted(expected),[x for x in actual if x not in expected][:2]
            print(lang or 'zh',width,'OK',flush=True)
        for key in ('#shots','.aimport','#architecture'):
            loc(key+' [data-photo]').first.click()
            loc('.gs dialog [data-close]').click()
    browser.close()
server.shutdown()
assert not errors,errors
print('Verified 132 trials, 133 PNGs, seven downloads and both languages.')
