"""Run against the built site. Requires Python Playwright and Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import csv,functools,hashlib,json,http.server,threading,sys
assert __debug__
root=Path(__file__).resolve().parents[2]/'site/dist'
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
slug='hw05-m03a-v06'
assets=root/'assets'/slug
files=root/'assets/files'
def load(s):return json.loads((files/(slug+s)).read_text('utf8'))
data=load('.json')
with (files/(slug+'.csv')).open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
assert rows==data['grading'] and len(rows)==384
with (files/(slug+'-pairs.csv')).open(encoding='utf8',newline='') as f:pairs=list(csv.DictReader(f))
assert len(pairs)==4266
assert {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in assets.glob('*.png')}==data['screens'] and len(data['screens'])==385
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
        for src in ('hw05','hw05-m03a-v05','lab'):
            assert './'+name in (root/(src+lang+'.html')).read_text('utf8'),src
        page.goto(host+'hw05'+lang+'.html')
        assert loc('.hero .actions a').first.get_attribute('href')=='./'+name

        page.goto(host+'hw05-m03a-v05'+lang+'.html#case-U4')
        assert loc('#case-U4').is_visible() and loc('[data-route]').count()==228
        page.goto(host+name+'#case-W33')
        assert loc('#case-W33').is_visible(),errors
        assert loc('.gfull tbody tr').count()==96 and loc('.averdict').count()==384
        assert loc('.gprompt small a').count()==64
        assert loc('.gdownloads a').count()==10
        assert loc('#case-U4 .graw').count()==2
        for key,n in [('pair',711)]:
            page.wait_for_function("([key,n])=>document.querySelector('#'+key+'-browser [data-chosen]').length===n",arg=[key,n])
        assert not errors,errors
        assert loc('a:not([href^="#pair-"])').evaluate_all("""links=>links.every(a=>!a.hash||a.pathname!==location.pathname||!!document.getElementById(a.hash.slice(1)))""")
        for href in loc('a[download],a[data-photo]').evaluate_all('links=>links.map(x=>x.getAttribute("href"))'):
            assert (root/href).is_file(),href
        assert loc('article.general6 > section').count()==10
        assert loc('article.general6 nav a').count()==10
        assert loc('.m3refs a').count()==2
        assert loc('.m3refs a').first.get_attribute('href')=='./hw05-m03a-v05'+lang+'.html'
        assert loc('.gengine').count()==384
        for width,height in [(1360,940),(390,844),(320,760),(768,960)]:
            page.set_viewport_size(dict(width=width,height=height))
            page.evaluate('window.scrollTo(0,0)')
            page.evaluate('document.fonts.ready')
            if width in (1360,390):
                page.screenshot(path=out/f'hero{lang}{width}.png')
                loc('#architecture img').evaluate('im=>im.decode()')
                loc('#architecture .magAppschematic').screenshot(path=out/f'arch{lang}{width}.png')
                loc('#pairs .pairChart').screenshot(path=out/f'chart{lang}{width}.png')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,lang,'layout')
            for key,n in [('blind',64),('target',16),('regression',16),('recovered',16),('fixed',13),('miss',18),('held',8),('false_hold',4),('wrong_released',11),('fih',2),('all',96)]:
                loc(f'[data-filter={key}]').click()
                assert loc('[data-choice]:visible').count()==n,(key,lang)
                assert loc('[data-card]:visible').count()==1
            loc('[data-choice=W33]').click()
            loc('[data-step="1"]').click()
            loc('[data-step="-1"]').click()
            assert loc('#case-W33').is_visible()
            loc('#case-W33 [data-photo]').first.click()
            page.keyboard.press('ArrowRight')
            assert loc('dialog[open] img').get_attribute('src').endswith('sem5-W33.png')
            page.keyboard.press('Escape')

            for key,group,n,fail in [('pair','edge',24,15),('pair','previous',207,12),('pair','space',96,0),('pair','target',96,0)]:
                browser_box=loc('#'+key+'-browser')
                browser_box.locator('[data-set='+group+']').click()
                assert browser_box.locator('option').count()==n+5
                browser_box.locator('[data-outcome]').select_option('fail')
                assert browser_box.locator('[data-chosen] option').count()==fail
                if fail>1:
                    browser_box.locator('[data-dir="1"]').click()
                    browser_box.locator('[data-dir="-1"]').click()
                else:
                    assert browser_box.locator('[data-dir="1"]').is_disabled()
                    assert not browser_box.locator('.pairSpec').is_visible()
                browser_box.locator('[data-set=all]').click()
                browser_box.locator('[data-outcome]').select_option('all')
            if width in (1360,390):
                loc('#pair-browser').screenshot(path=out/f'pair{lang}{width}.png')
                loc('#case-W33').screenshot(path=out/f'case{lang}{width}.png')
            actual=loc('[data-choice]').evaluate_all("""els=>els.flatMap(a=>{
              a.click();const c=document.querySelector('[data-card]:not([hidden])');
              return [...c.querySelectorAll('[data-route]')].map(e=>[c.dataset.card,e.dataset.route,
               e.querySelector('pre').textContent,e.querySelector('.graw pre')?.textContent||null,
               e.querySelector('img').src.split('/').pop(),!e.querySelector('.wrong'),document.documentElement.scrollWidth<=innerWidth]);
            })""")
            hold='Held for manual review' if lang else '未放行 · 需要人工复核'
            expected=[[r['case'],r['route'],r['final'] or hold,r['raw'] if r['raw']!=r['final'] else None,r['screenshot'],r['passed']=='True',True] for r in rows]
            assert actual==expected,[(x[:2],x[-1]) for x in actual if x not in expected][:5]

            for tag,table in [('pair',pairs)]:
                values=loc('#'+tag+'-browser [data-chosen]').evaluate("""s=>[...s.options].flatMap(o=>{
                  s.value=o.value;s.onchange();const el=s.closest('.probe5');
                  return [...el.querySelectorAll('.pairDecision')].map(d=>[o.value,d.querySelector('pre').textContent,d.querySelector('code').textContent]);
                })""")
                expected=[[r['id']+('-'+r['form'] if r['form']!='original' else ''),r['final'] or ('Held' if lang else '未放行'),r['rule']] for r in table]
                assert values==expected,(tag,lang,width)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            print(lang or 'zh',width,'OK',flush=True)
        for key in ('X100','X115','X119','X120'):
            loc('a[href="#pair-'+key+'"]').click()
            page.wait_for_function("f=>document.querySelector('#pair-browser [data-chosen]').value===f",arg=key)
        page.reload()
        page.wait_for_function("()=>document.querySelector('#pair-browser [data-chosen]').value==='X120'")
        for key in ('#shots','.aimport','#architecture'):
            loc(key+' [data-photo]').first.click()
            loc('.gs dialog [data-close]').click()
    browser.close()
server.shutdown()
assert not errors,errors
print('Verified both languages, all 384 records, 385 captures, 4266 offline decisions and 10 downloads.')
