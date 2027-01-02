"""Run against the built site. Requires Python Playwright and Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import csv,functools,hashlib,json,http.server,threading,sys
assert __debug__
root=Path(__file__).resolve().parents[2]/'site/dist'
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
slug='hw05-m03a-v05'
assets=root/'assets'/slug
files=root/'assets/files'
def load(s):return json.loads((files/(slug+s)).read_text('utf8'))
data=load('.json')
with (files/(slug+'.csv')).open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
assert rows==data['grading'] and len(rows)==228
with (files/(slug+'-pairs.csv')).open(encoding='utf8',newline='') as f:pairs=list(csv.DictReader(f))
assert len(pairs)==1242
assert {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in assets.glob('*.png')}==data['screens'] and len(data['screens'])==229
with (files/(slug+'-variants.csv')).open(encoding='utf8',newline='') as f:variants=list(csv.DictReader(f))
assert len(variants)==2304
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
        for src in ('hw05','hw05-m03a-v04','lab'):
            assert './'+name in (root/(src+lang+'.html')).read_text('utf8'),src
        page.goto(host+'hw05'+lang+'.html')
        assert loc('.hero .actions a').first.get_attribute('href')=='./'+name

        page.goto(host+'hw05-m03a-v04'+lang+'.html#case-U4')
        assert loc('#case-U4').is_visible() and loc('[data-route]').count()==156
        page.goto(host+name+'#case-V36')
        assert loc('#case-V36').is_visible(),errors
        assert loc('.gfull tbody tr').count()==76 and loc('.averdict').count()==228
        assert loc('.gprompt small a').count()==48
        assert loc('.gdownloads a').count()==11
        assert loc('#case-U4 .graw').count()==2
        for key,n in [('pair',207),('variant',384)]:
            page.wait_for_function("([key,n])=>document.querySelector('#'+key+'-browser [data-chosen]').length===n",arg=[key,n])
        assert not errors,errors
        assert loc('a').evaluate_all("""links=>links.every(a=>!a.hash||a.pathname!==location.pathname||!!document.getElementById(a.hash.slice(1)))""")
        for href in loc('a[download],a[data-photo]').evaluate_all('links=>links.map(x=>x.getAttribute("href"))'):
            assert (root/href).is_file(),href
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
            for key,n in [('blind',48),('target',16),('regression',12),('changed',19),('recovered',12),('miss',15),('held',6),('false_hold',4),('wrong_released',10),('all',76)]:
                loc(f'[data-filter={key}]').click()
                assert loc('[data-choice]:visible').count()==n,(key,lang)
                assert loc('[data-card]:visible').count()==1
            loc('[data-choice=H12]').click()
            loc('[data-step="1"]').click()
            loc('[data-step="-1"]').click()
            assert loc('#case-H12').is_visible()
            loc('#case-H12 [data-photo]').first.click()
            page.keyboard.press('ArrowRight')
            assert loc('dialog[open] img').get_attribute('src').endswith('sem5-H12.png')
            page.keyboard.press('Escape')

            for key,group,n,fail in [('pair','hard',16,14),('variant','space',96,66)]:
                browser_box=loc('#'+key+'-browser')
                browser_box.locator('[data-set='+group+']').click()
                assert browser_box.locator('option').count()==n+5
                browser_box.locator('[data-outcome]').select_option('fail')
                assert browser_box.locator('[data-chosen] option').count()==fail
                browser_box.locator('[data-dir="1"]').click()
                browser_box.locator('[data-dir="-1"]').click()
                browser_box.locator('[data-set=all]').click()
                browser_box.locator('[data-outcome]').select_option('all')
            if width in (1360,390):
                loc('#pair-browser').screenshot(path=out/f'pair{lang}{width}.png')
                loc('#case-H12').screenshot(path=out/f'case{lang}{width}.png')
            actual=loc('[data-choice]').evaluate_all("""els=>els.flatMap(a=>{
              a.click();const c=document.querySelector('[data-card]:not([hidden])');
              return [...c.querySelectorAll('[data-route]')].map(e=>[c.dataset.card,e.dataset.route,
               e.querySelector('pre').textContent,e.querySelector('.graw pre')?.textContent||null,
               e.querySelector('img').src.split('/').pop(),!e.querySelector('.wrong'),document.documentElement.scrollWidth<=innerWidth]);
            })""")
            hold='Held for manual review' if lang else '未放行 · 需要人工复核'
            expected=[[r['case'],r['route'],r['final'] or hold,r['raw'] if r['raw']!=r['final'] else None,r['screenshot'],r['passed']=='True',True] for r in rows]
            assert actual==expected,[(x[:2],x[-1]) for x in actual if x not in expected][:5]

            for tag,table in [('pair',pairs),('variant',variants)]:
                values=loc('#'+tag+'-browser [data-chosen]').evaluate("""s=>[...s.options].flatMap(o=>{
                  s.value=o.value;s.onchange();const el=s.closest('.probe5');
                  return [...el.querySelectorAll('.pairDecision')].map(d=>[o.value,d.querySelector('pre').textContent,d.querySelector('code').textContent]);
                })""")
                expected=[[r['id']+('-'+r['form'] if tag=='variant' else ''),r['final'] or ('Held' if lang else '未放行'),r['rule']] for r in table]
                assert values==expected,(tag,lang,width)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            print(lang or 'zh',width,'OK',flush=True)
        for form in ('instruction','no_stop','space','unicode'):
            loc('a[href="#variant-P001-'+form+'"]').click()
            page.wait_for_function("f=>document.querySelector('#variant-browser [data-chosen]').value==='P001-'+f",arg=form)
        page.reload()
        page.wait_for_function("()=>document.querySelector('#variant-browser [data-chosen]').value==='P001-unicode'")
        for key in ('#shots','.aimport','#architecture'):
            loc(key+' [data-photo]').first.click()
            loc('.gs dialog [data-close]').click()
    browser.close()
server.shutdown()
assert not errors,errors
print('Verified both languages, all 228 records, 229 captures, 3546 offline decisions and 11 downloads.')
