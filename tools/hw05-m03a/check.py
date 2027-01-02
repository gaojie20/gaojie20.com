"""Run with Playwright (Chrome channel) after npm run build."""
from pathlib import Path
import functools,http.server,threading,json,sys,hashlib,csv
from collections import Counter
from statistics import mean
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[2]/'site/dist'
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(p)))
threading.Thread(target=server.serve_forever,daemon=True).start()
host='http://127.0.0.1:'+str(server.server_port)+'/'
data=json.loads((p/'assets/files/hw05-m03a.json').read_text('utf8'))
image_dir=p/'assets/hw05-m03a'
assert len(data['png_sha256'])==49
assert {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in image_dir.glob('*.png')}==data['png_sha256']
def read_csv(suffix):
    with (p/f'assets/files/hw05-m03a{suffix}.csv').open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))
rows=read_csv('')
assert Counter(r['kind'] for r in rows)=={'generation':37,'cancel':2,'release_previous_result_visible':1}
assert len(data['rows'])==len(rows)
for row,record in zip(rows,data['rows']):
    assert row['screenshot'] in data['png_sha256']
    assert all(value==str(record.get(k,'') if record.get(k) is not None else '') for k,value in row.items()),row['label']
fixed=read_csv('-fixed')
assert fixed==[r for r in rows if r['case'] not in ('','custom')]
assert len(fixed)==24 and len(data['comparison']['B']['cases'])==12
for case in data['comparison']['B']['cases']:
    pair=[r for r in fixed if r['case']==case]
    assert {r['label'] for r in pair}=={'A-'+case+('-bottom' if case=='X04' else ''),'B-'+case}
    assert len({r['prompt'] for r in pair})==1
    for r in pair:
        assert r['output']==data['comparison'][r['label'][0]]['cases'][case]['output']
gpu=read_csv('-vulkan')
assert gpu==rows[-6:] and len({(r['prompt'],r['output']) for r in gpu})==1
for backend,ms in [('CPU',2849.5),('Vulkan0',12205)]:
    times=[int(r['ui_final_set_ms']) for r in gpu if r['load']=='resident' and r['backend']==backend]
    assert len(times)==2 and mean(times)==ms
print('49 images, 40 records, 12 pairs and 6 backend runs verified.',flush=True)
cross=json.loads((p/'assets/files/hw05-m03a-cross.json').read_text('utf8'))
assert len(cross['rows'])==48 and len(cross['other'])==16
assert {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'assets/hw05-m03a-cross').glob('*.png')}==cross['png_sha256']
assert len(read_csv('-cross'))==48
assert all(all(str(r[k])==v for k,v in c.items()) for r,c in zip(cross['rows'],read_csv('-cross')))
expected={(r['case_id'],r['session'],r['engine']):r['output'] for r in cross['rows']}
assert len(expected)==48
print('Repeat data verified including',len(cross['png_sha256']),'images.',flush=True)
errors=[]
def check_width(page,id):
 result=page.evaluate('''()=>[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('.m3 *')].filter(el=>el.offsetWidth && el.getBoundingClientRect().right>innerWidth+4 && !el.closest('.magApptableBox')).map(el=>el.className).slice(0,5)]''')
 if result[0]>1 or result[1]:errors.append([id,result])
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 page=b.new_page(viewport={'width':1360,'height':930},reduced_motion='reduce')
 page.set_default_timeout(6500)
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('response',lambda r:errors.append([r.status,r.url]) if r.status>=400 else None)
 page.route('https://**',lambda r:r.abort())
 for lang in ('','-en'):
    for width in (1360,390,320,768):
        ident=lang+str(width)
        page.set_viewport_size({'width':width,'height':930})
        page.goto(host+'hw05-m03a'+lang+'.html',wait_until='domcontentloaded')
        page.evaluate('document.fonts.ready')
        check_width(page,ident)
        if width in (1360,390):
            page.screenshot(path=out/('hero'+ident+'.png'))
        print(ident,'loaded',flush=True)
        panels=page.locator('.m3cross')
        assert panels.count()==12
        panels.evaluate_all('list=>list.forEach(el=>el.open=true)')
        check_width(page,ident+'-cross')
        for i,k in enumerate(sorted({r['case_id'] for r in cross['rows']})):
            assert panels.nth(i).locator('pre').all_text_contents()==[expected[k,s,e] for s in '12' for e in 'BA']
        panels.evaluate_all('list=>list.forEach(el=>el.open=false)')
        if width in (320,768):continue
        page.locator('#cross').evaluate('el=>el.scrollIntoView()')
        page.screenshot(path=out/('cross'+ident+'.png'))
        panels.first.locator('summary').click()
        panels.first.locator('.m3zoom').first.click()
        page.keyboard.press('ArrowRight')
        assert 'S1B1' in page.locator('dialog.m3viewer img').get_attribute('src')
        page.keyboard.press('Escape')
        links=page.locator('.m3').evaluate('el=>[...el.querySelectorAll("section a[href],section img[src],.m3phones img[src]")].map(n=>n.getAttribute("href")||n.getAttribute("src"))')
        assert len({link for link in links if link.endswith('.png')})==49+len(cross['png_sha256'])
        for link in links:
            if link.startswith('#'):assert page.locator(link).count(),link
            elif not link.startswith('https:'):
                name,_,anchor=link.partition('#')
                assert (p/name).is_file(),name
                if anchor:assert 'id="'+anchor+'"' in (p/name).read_text('utf8'),link
        for key,item in data['comparison']['B']['cases'].items():
            page.locator('[data-question="'+key+'"]').click()
            assert page.locator('.m3answer:visible').count()==1
            selected=page.locator('#case-'+key)
            assert selected.is_visible()
            answers=selected.locator('pre').all_text_contents()
            assert answers==[item['output'],data['comparison']['A']['cases'][key]['output']],key
            check_width(page,ident+key)
            if key=='T01':
                page.locator('.m3cases').screenshot(path=out/('pair'+ident+'.png'))
                selected.locator('[data-photo]').first.click()
                page.locator('.m3viewer[open]').wait_for()
                page.keyboard.press('ArrowRight')
                assert 'A-T01' in page.locator('dialog.m3viewer img').get_attribute('src')
                page.keyboard.press('Escape')
                assert not page.locator('dialog.m3viewer').is_visible()
        for i in [1,2,3]:
            page.locator('.m3gallery').nth(i).locator('..').locator('summary').click()
        assert page.locator('#shots .m3gallery img:visible').count()==24
        assert page.locator('.m3damage img:visible').count()==4
        page.locator('.m3gallery a').last.click()
        page.locator('.m3viewer [data-close]').click()
        for idx,name in enumerate(['runtime','pipeline']):
            diagram=page.locator('.m3 .magAppschematic').nth(idx)
            diagram.scroll_into_view_if_needed()
            diagram.locator('img').evaluate('e=>e.decode()')
            if width==1360:diagram.screenshot(path=out/(name+lang+'.png'))
            diagram.locator('[data-photo]').click()
            page.keyboard.press('Escape')
        page.locator('.m3bars').screenshot(path=out/('plot'+ident+'.png'))
        for doc in ('hw05','lab','hw05-npu-app'):
            page.goto(host+doc+lang+'.html')
            assert page.locator('a[href="./hw05-m03a'+lang+'.html"]').count()>0,doc
            if doc=='hw05':
                assert 'hw05-m03a' in page.locator('.hero .actions a').first.get_attribute('href')
                page.screenshot(path=out/('home'+ident+'.png'))
                check_width(page,doc+ident)
 b.close()
server.shutdown()
print('Findings:',errors[:10])
assert not errors
