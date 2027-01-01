"""Refresh the portable website from brand/ and the standalone pages.

Run with Python 3.10+ and fonttools[woff]. The router must work when a host
serves index.html for every path, including requests for styles and fonts.
"""
from base64 import b64encode
from io import BytesIO
import json
from pathlib import Path
import re

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "brand"
ROUTER = "<!-- LAB_ROUTER -->"
GENERATED = re.compile(r"<!-- VI20 -->.*?<!-- /VI20 -->", re.S)
LOGO = re.compile(r'(<a class="(?:brand )?vi-logo" [^>]+>).*?</a>', re.S)


def encode(data):
    return b64encode(data).decode("ascii")


def face(filename, alias, text):
    font = TTFont(BRAND / "fonts" / (filename + ".ttf"), recalcTimestamp=False)
    options = subset.Options()
    options.hinting = False
    options.name_IDs = ["*"]
    pack = subset.Subsetter(options=options)
    pack.populate(text=text)
    pack.subset(font)
    for name in font["name"].names:
        if name.nameID in {1, 3, 4, 6, 16, 21, 25}:
            name.string = alias.replace(" ", "").encode(name.getEncoding())
    font.flavor = "woff2"
    data = BytesIO()
    font.save(data)
    return (f"@font-face{{font-family:'{alias}';font-display:swap;font-weight:100 700;"
            f"src:url(data:font/woff2;base64,{encode(data.getvalue())}) format('woff2')}}\n")


def stylesheet(source):
    latin = "".join(map(chr, range(32, 256))) + "—–×℃°·“”‘’↗↓↑→←…"
    han = "".join(sorted(set(re.findall(r"[\u3000-\u9fff\uff01-\uff65]", source))))
    return ('<style id="vi20">\n'
            + face("ibmplexsans", "Lab Plex", latin)
            + face("jetbrainsmono", "Lab Mono", latin)
            + face("notosanssc", "Lab Han", han)
            + (BRAND / "04-system/tokens.css").read_text("utf8")
            + (ROOT / "tools/vi20.css").read_text("utf8") + "</style>")


def refresh(page, style, dark=False):
    variant = "reverse" if dark else "standard"
    logo = (BRAND / f"01-logo/horizontal-{variant}.svg").read_text("utf8").strip()
    icon = encode((BRAND / "02-digital/favicon-light.svg").read_text("utf8").encode())
    color = "#151819" if dark else "#f1efe5"
    head = (f'<!-- VI20 --><meta name="gaojie20-vi" content="20deg">\n'
            f'<meta name="theme-color" content="{color}">\n'
            f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{icon}">\n'
            f'{style}<!-- /VI20 -->')
    if len(LOGO.findall(page)) != 1 or page.count("</head>") != 1:
        raise ValueError("Expected one logo and a complete head")
    return LOGO.sub(lambda m: m[1] + logo + "</a>", page).replace("</head>", head + "</head>")


def literal(value):
    return json.dumps(value, ensure_ascii=False).replace("<", r"\u003c")


def kit_data(home):
    """Embed previews so a catch-all host can serve them without asset routes."""
    data = {}
    for shape in ("horizontal", "mark", "stacked"):
        for variant in ("standard", "reverse"):
            key = f"{shape}-{variant}"
            svg = (BRAND / f"01-logo/{key}.svg").read_text("utf8").encode()
            data[key] = "data:image/svg+xml;base64," + encode(svg)
    movie = BRAND / "05-motion/G20-intro.mp4"
    data["film"] = "data:video/mp4;base64," + encode(movie.read_bytes())
    home, count = re.subn(r'(<script type="application/json" id="kitData">).*?(</script>)',
                          lambda m: m[1] + literal(data) + m[2], home, flags=re.S)
    if count != 1:
        raise ValueError("Missing Media Kit previews")
    return home


def main():
    paths = [ROOT / p for p in ("index.html", "lab/index.html", "hw03.html", "hw03-unlock.html",
                                "hw03-flow.html", "hw03-threshold.html")]
    home, routes = paths[0].read_text("utf8").split(ROUTER)
    pages = [GENERATED.sub("", page) for page in [home] + [p.read_text("utf8") for p in paths[1:]]]
    style = stylesheet("".join(pages) + (ROOT / "lab/lab.js").read_text("utf8"))
    output = [refresh(page, style, i >= 2) for i, page in enumerate(pages)]
    body = output[1].split("<body>")[1].split("</body>")[0]
    routes, count = re.subn(r"(?m)^document\.body\.innerHTML=.*$",
                            lambda m: "document.body.innerHTML=" + literal(body) + ";", routes)
    if count != 1:
        raise ValueError("Missing lab router")
    # Keep a single shared stylesheet in the entry point, including on article routes.
    for key, page in zip(("article", "entry", "flowNote", "thresholdNote"), output[2:], strict=True):
        data = literal(page.replace(style, ""))
        routes, count = re.subn(rf"const {key} = new DOMParser\(\).parseFromString\(.*$",
                                lambda m: f"const {key} = new DOMParser().parseFromString({data}, 'text/html');",
                                routes, flags=re.M)
        if count != 1:
            raise ValueError(f"Missing {key} router")
    output[0] = kit_data(output[0]) + ROUTER + routes
    for path, page in zip(paths, output):
        if path.read_text("utf8") != page:
            path.write_text(page, "utf8", newline="\n")
            print("Updated", path.name, len(page.encode()))


if __name__ == "__main__":
    main()
