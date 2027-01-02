"""Render 1200 × 630 sharing cards from the built bilingual profile.
Run after editing the profile graphic or title. Rebuild the site after rendering.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

layout = """
body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative}
body>*:not(main),main>*:not(.profile),.profile>*:not(.profileIntro),
.profileIntro p,.profileIntro .actions,.profileIntro .eyebrow{display:none!important}
body .profile{width:auto;margin:0 63px}
body .profileIntro{display:grid;grid-template-columns:54% 46%;height:530px;gap:0;padding:32px 0 0}
body .profileIntro>div:before{content:'';display:block;width:270px;height:54px;background:url(./assets/horizontal-standard.svg) no-repeat left center;background-size:contain}
body[data-page=about] .profileIntro h1{font-size:69px;margin:44px 0 18px;line-height:1.16}
body[data-page=about] .profileIntro h1:lang(en){font-size:49px}
body .profileIntro>div:after{display:block;content:'GAOJIE20.COM';margin-top:52px;font:550 18px var(--mono);letter-spacing:.14em}
body .profile>.rule{display:block!important;margin-top:28px;height:18px}
body .scalePlate{width:100%}
"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width':1200,'height':630},reduced_motion='reduce')
    for suffix in ('','-en'):
        page.goto(Path(f'dist/about{suffix}.html').resolve().as_uri())
        page.add_style_tag(content=layout)
        page.evaluate('document.fonts.ready')
        page.wait_for_load_state('networkidle')
        page.screenshot(path=f'public/assets/brand-cover{suffix}.png')
    browser.close()
