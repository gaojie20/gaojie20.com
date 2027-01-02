"""Run against the built site. Requires Python Playwright and Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import csv,functools,hashlib,json,http.server,threading,sys
assert __debug__
root=Path(__file__).resolve().parents[2]/'site/dist'
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
slug='hw05-m03a-v04'
assets=root/'assets'/slug
files=root/'assets/files'
def load(s):return json.loads((files/(slug+s)).read_text('utf8'))
data=load('.json')
with (files/(slug+'.csv')).open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
assert rows==data['grading'] and len(rows)==156
with (files/(slug+'-pairs.csv')).open(encoding='utf8',newline='') as f:pairs=list(csv.DictReader(f))
assert len(pairs)==380
assert {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in assets.glob('*.png')}==data['screens'] and len(data['screens'])==157
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
host=f'http://127.0.0.1:{server.server_port}/'
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    page=browser.new_page(reduced_motion='reduce')
    page.set_default_timeout(12000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append(r.url) if r.status>=400 and r.url.startswith(host) else None)
    page.route('https://**',lambda route:route.abort())
    loc=page.locator
    for lang in ('','-en'):
        name=slug+lang+'.html'
        for src in ('hw05','hw05-m03a-v03','lab'):
            assert './'+name in (root/(src+lang+'.html')).read_text('utf8'),src
        page.goto(host+'hw05'+lang+'.html')
        assert loc('.hero .actions a').first.get_attribute('href')=='./'+name
        page.goto(host+'hw05-m03a-v03'+lang+'.html#case-U4')
        assert loc('#case-U4').is_visible() and loc('[data-route]').count()==132
        loc('[data-choice=X04]').click()
        loc('#case-X04 [data-photo]').first.click()
        page.keyboard.press('ArrowRight')
        assert loc('dialog[open] img').get_attribute('src').endswith('sem3-X04.png')
        page.keyboard.press('Escape')
        page.goto(host+name+'#case-R3')
        assert loc('#case-R3').is_visible(),errors
        assert loc('.gfull tbody tr').count()==52 and loc('.averdict').count()==156
        assert loc('.gprompt small a').count()==32
        assert loc('.gdownloads a').count()==7
        assert loc('[data-pair]').count()==95
        assert loc('#case-U4 .graw').count()==2
        assert not errors,errors
        assert loc('a').evaluate_all("""links=>links.every(a=>!a.hash||a.pathname!==location.pathname||!!document.getElementById(a.hash.slice(1)))""")
        for href in loc('a[download],a[data-photo]').evaluate_all('links=>links.map(x=>x.getAttribute("href"))'):
            assert (root/href).is_file(),href
        for width,height in [(768,960),(1360,940),(390,844),(320,760)]:
            page.set_viewport_size(dict(width=width,height=height))
            page.evaluate('window.scrollTo(0,0)')
            page.evaluate('document.fonts.ready')
            if width in (1360,390):
                page.screenshot(path=out/f'hero{lang}{width}.png')
                loc('#architecture .magAppschematic').screenshot(path=out/f'arch{lang}{width}.png')
                loc('#pairs .pairChart').screenshot(path=out/f'chart{lang}{width}.png')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,lang,'layout')
            for key,n in [('blind',32),('target',12),('regression',8),('changed',11),('recovered',5),('miss',7),('held',3),('all',52)]:
                loc(f'[data-filter={key}]').click()
                assert loc('[data-choice]:visible').count()==n,(key,lang)
                assert loc('[data-card]:visible').count()==1
            loc('[data-choice=H12]').click()
            loc('[data-step="1"]').click()
            loc('[data-step="-1"]').click()
            assert loc('#case-H12').is_visible()
            loc('#case-H12 [data-photo]').first.click()
            page.keyboard.press('ArrowRight')
            assert loc('dialog[open] img').get_attribute('src').endswith('sem4-H12.png')
            page.keyboard.press('Escape')
            loc('[data-pick=stress]').click()
            assert loc('[data-pair-choice] option').count()==12
            loc('[data-pair-filter]').select_option('miss')
            assert loc('[data-pair-choice] option').count()==9
            loc('[data-pair-filter]').select_option('false')
            assert loc('[data-pair-choice] option').count()==2
            loc('[data-pair-step="1"]').click()
            assert loc('#pair-90').is_visible()
            loc('[data-pair-step="-1"]').click()
            assert loc('#pair-89').is_visible()
            if width in (1360,390):
                loc('#pair-explorer').screenshot(path=out/f'pair{lang}{width}.png')
                loc('#case-H12').screenshot(path=out/f'case{lang}{width}.png')
            loc('[data-pair-filter]').select_option('all')
            actual=loc('[data-choice]').evaluate_all("""els=>els.flatMap(a=>{
              a.click();const c=document.querySelector('[data-card]:not([hidden])');
              return [...c.querySelectorAll('[data-route]')].map(e=>[c.dataset.card,e.dataset.route,
               e.querySelector('pre').textContent,e.querySelector('.graw pre')?.textContent||null,
               e.querySelector('img').src.split('/').pop(),!e.querySelector('.wrong'),document.documentElement.scrollWidth<=innerWidth]);
            })""")
            hold='Held for manual review' if lang else '未放行 · 需要人工复核'
            expected=[[r['case'],r['route'],r['final'] or hold,r['raw'] if r['raw']!=r['final'] else None,r['screenshot'],r['passed']=='True',True] for r in rows]
            assert actual==expected,[(x[:2],x[-1]) for x in actual if x not in expected][:5]
            values=loc('[data-pair-choice]').evaluate("""s=>[...s.options].flatMap(o=>{
              s.value=o.value;s.onchange();const el=document.querySelector('[data-pair]:not([hidden])');
              return [...el.querySelectorAll('.pairDecision')].map(d=>[el.dataset.pair,d.querySelector('pre').textContent,d.querySelector('code').textContent,document.documentElement.scrollWidth<=innerWidth]);
            })""")
            assert values==[[r['id'].zfill(2),r['final'] or ('Held for review' if lang else '未放行'),r['rule'],True] for r in pairs],('pairs',lang,width)
            print(lang or 'zh',width,'OK',flush=True)
        for key in ('#shots','.aimport','#architecture'):
            loc(key+' [data-photo]').first.click()
            loc('.gs dialog [data-close]').click()
    browser.close()
server.shutdown()
assert not errors,errors
print('Verified 156 runs, 157 PNGs, 380 pair decisions, seven downloads and both languages.')