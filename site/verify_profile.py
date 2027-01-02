"""Run in site/ with a local server serving dist/ on the given port."""
from pathlib import Path
from urllib.parse import urlsplit
import json, re, sys
from playwright.sync_api import sync_playwright

root = Path('dist')
base = 'http://127.0.0.1:'+ (sys.argv[1] if len(sys.argv)>1 else '4960') + '/'
output = Path('qa/profile')
output.mkdir(parents=True,exist_ok=True)
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    page = browser.new_page(reduced_motion='reduce')
    page.set_default_timeout(5000)
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 else None)
    # Exercise the site's real click handler without replacing the desktop clipboard.
    page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{window.lastCopy=s}}})")
    for lang in ('','-en'):
        for slug in ('index','about','media'):
            filename = ('en' if slug=='index' and lang else slug+lang)+'.html'
            page.goto(base+filename)
            page.evaluate("document.fonts.ready")
            get=lambda s,a='content': page.locator(s).get_attribute(a)
            canon = 'https://gaojie20.com/'+('' if filename=='index.html' else filename[:-5])
            assert get('[rel=canonical]','href')==get('[property="og:url"]')==canon
            assert get('[name=description]')==get('[property="og:description"]')==get('[name="twitter:description"]')
            assert page.title()==get('[property="og:title"]')
            assert page.locator('link[hreflang]').count()==3
            assert page.locator('h1').count()==1
            graph=json.loads(page.locator('script[type="application/ld+json"]').text_content())['@graph']
            assert graph[0]['name']=='gaojie20 Lab' and graph[-1]['url']==canon
            assert graph[-1]['@type']=={'index':'WebPage','about':'AboutPage','media':'CollectionPage'}[slug]
            image = root/urlsplit(get('[property="og:image"]')).path.lstrip('/')
            assert image.exists() and image.name=='brand-cover'+lang+'.png'
            if slug=='index':
                assert 'HW-05' not in page.inner_text('main')
                continue
            assert 'HW-03' not in get('[name=description]')
            for link in page.locator('main a[href]').evaluate_all('els=>els.map(e=>e.getAttribute("href"))'):
                u=urlsplit(link)
                if u.scheme: continue
                dst=root/(u.path or filename)
                assert dst.is_file(),dst
                if u.fragment:assert 'id="'+u.fragment+'"' in dst.read_text(encoding='utf8'),link
            for width in (1440,1024,768,720,430,390,360,320):
                page.set_viewport_size(dict(width=width,height=900))
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(filename,width)
                if width in (1440,390,320):page.screenshot(path=output/f'{slug}{lang}-{width}.png')
            page.set_viewport_size(dict(width=390,height=844))
            page.click('#hamburger')
            assert page.locator('nav.open a[href="./about'+lang+'.html"]').is_visible()
            page.click('#hamburger')
            if slug=='about':
                assert page.locator('.areas a').count()==5
                assert page.locator('.profileSection').count()==6
                assert page.locator('.profileIndex a').count()==6
                assert page.locator('.rigLineup a').count()==3
                for section in ('platforms','output','founder'):
                    page.locator('.profileIndex a[href="#'+section+'"]').click()
                    page.wait_for_url(base+filename+'#'+section)
                    page.screenshot(path=output/f'{section}{lang}.png')
                page.locator('a[href="#datasets"]').click()
                page.locator('#datasets[open]').wait_for()
                assert page.locator('.csvGroup [download]').count()==len(list((root/'assets/files').glob('*.csv')))
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                with page.expect_download() as download:page.locator('.csvGroup [download]').first.click()
                assert download.value.path().read_bytes()==(root/'assets/files'/download.value.suggested_filename).read_bytes()
                page.locator('a.switch[lang="'+('zh-CN' if lang else 'en')+'"]').click()
                page.wait_for_url(base+('about.html' if lang else 'about-en.html')+'#datasets')
                page.locator('#datasets[open]').wait_for()
            else:
                for code in ('en','zh-CN'):
                    page.click('[data-bio="'+code+'"]')
                    active=page.locator('.pressText:visible')
                    assert active.get_attribute('id')=='profile-'+code
                    active.locator('button').click()
                    text=page.evaluate('window.lastCopy')
                    assert text=='\n\n'.join(active.locator('p').all_text_contents())
                    with page.expect_download() as download:active.locator('a[download]').click()
                    assert text in download.value.path().read_text(encoding='utf8')
                for proof in ('mark-standard','manual'):
                    page.locator('.proof[data-preview="'+proof+'"]').click()
                    page.locator('#lightbox[open]').wait_for()
                    page.wait_for_function('document.querySelector("#lightbox .inspect img").naturalWidth>0')
                    page.keyboard.press('Escape')
                assert page.locator('#logos a[download]').count()==24
            print(filename,'OK',flush=True)
    browser.close()
assert not errors,errors
print('SEO, mobile layouts, navigation, files and media checks passed.')
