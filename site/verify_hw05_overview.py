"""Run after an Astro build in site/. Only uses local assets."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
import functools
import http.server
import threading

root = Path("dist").resolve()
out = Path("qa/hw05-overview")
out.mkdir(parents=True, exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = http.server.ThreadingHTTPServer(("127.0.0.1",0), functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page(reduced_motion="reduce")
    page.set_default_timeout(4000)
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.on("response",lambda r: errors.append((r.status,r.url)) if r.status>=400 else None)
    for lang in ("","-en"):
        home = base+"hw05"+lang+".html"
        for slug in ("","-m02","-m02b","-m02c","-npu","-npu-freq","-npu-ops","-uniai"):
            page.goto(base+"hw05"+slug+lang+".html")
            page.evaluate("document.fonts.ready")
            for w in (1440,1024,768,740,390,360,320):
                page.set_viewport_size(dict(width=w,height=900))
                if page.evaluate("document.documentElement.scrollWidth>innerWidth"):
                    errors.append(("overflow",slug,lang,w,page.evaluate("""[...document.querySelectorAll('body *')].filter(x=>x.getBoundingClientRect().right>innerWidth+1).map(x=>x.tagName+'.'+x.className).slice(0,5)""")))
                if not slug and w in (1440,390,320):
                    page.screenshot(path=out/f"hero{lang}-{w}.png")
                assert page.locator(".phoneTopics a:visible").count()==4
            if not slug:
                assert page.locator(".hwTopics b").all_text_contents()==["M01","M02","M02-B","M02-C"]
                assert page.locator(".chapter").count()==5
                assert page.locator(".magPlan details").count()==6
                assert page.locator("#reports .study").count()>=8
                assert page.locator(".primaryFacts dd").count()==7
                assert sorted(page.locator(".magData [download]").evaluate_all("a=>a.map(x=>x.href.split('/').pop())"))==sorted(p.name for p in (root/"assets/files").glob("hw05-*.csv"))
            if slug and slug!="-npu":
                assert page.locator("#chart").count()==1
        for w in (390,320):
            page.set_viewport_size(dict(width=w,height=740))
            page.goto(home)
            page.click("#hamburger")
            page.screenshot(path=out/f"menu{lang}-{w}.png")
            assert page.locator(".hw05Shortcuts a:visible").count()==8
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            page.locator(".hw05Shortcuts a",has_text="M02").first.click()
            assert page.url.endswith("hw05-m02"+lang+".html")
            page.locator(".hwTopics a").last.click()
            assert page.url.endswith("hw05-m02b"+lang+".html")
            page.locator(".phoneTopics a").nth(2).click()
            page.select_option("#edgecase",index=0)
            assert page.inner_text("#msC")=="22,602 ms"
            page.locator(".phoneTopics a").first.click()
            page.click(".zoom")
            assert page.locator("#big[open] img").get_attribute("src").endswith("mag1-white.png")
            page.keyboard.press("Escape")
            page.locator(".hwTopics a").first.click()
            page.locator("#m01[open]").wait_for(state="visible")
            page.locator(".mrow summary").first.click()
            assert page.locator(".mrow[open] .msamples span").count()==7
            page.locator(".switch[lang='zh-CN']" if lang else ".switch[lang='en']").click()
            page.wait_for_url(base+"hw05"+("" if lang else "-en")+".html#m01")
            page.locator("#m01[open]").wait_for(state="visible")
            page.goto(home+"#reports")
            page.click("#reverse")
            assert page.locator("#reports details[open] b").first.inner_text()=="M01"
            page.locator("#plan-M02 summary").click()
            page.locator("#plan-M02 .jump").click()
            page.wait_for_url(home+"#study-hw05-m02-40")
            page.locator("#study-hw05-m02-40[open]").wait_for(state="visible")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.goto(home)
        page.reload()
        for section in ("plan","reports","measurements","device"):
            page.set_viewport_size(dict(width=390,height=844))
            page.goto(home+"#"+section)
            page.evaluate("document.fonts.ready")
            page.screenshot(path=out/f"{section}{lang}.png")
    browser.close()
server.shutdown()
assert not errors, errors
print("HW-05: 16 pages x 7 widths, bilingual menus and navigation, reports, charts and data links OK")
