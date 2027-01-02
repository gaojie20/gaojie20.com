"""Notify Bing of canonical page changes after the public site deploys."""
from argparse import ArgumentParser
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

HOST = 'gaojie20.com'
ORIGIN = 'https://' + HOST + '/'
DIST = Path('site/dist')
MAP = 'sitemap.xml'
KEY = 'indexnow-key.txt'
ENDPOINT = 'https://www.bing.com/indexnow'
HEADERS = {'User-Agent': 'gaojie20-Lab/1.0 (+https://gaojie20.com/)', 'Cache-Control': 'no-cache'}
INITIAL = {'', 'en', 'about', 'about-en', 'media', 'media-en'}


def git(*args):
    return subprocess.check_output(['git', *args])


def pages(xml):
    result = {}
    for node in ET.fromstring(xml).findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url'):
        url = node.findtext('{http://www.sitemaps.org/schemas/sitemap/0.9}loc') or ''
        if not url.startswith(ORIGIN) or not re.fullmatch(r'[a-z0-9-]*', url[len(ORIGIN):]):
            raise ValueError('Unexpected canonical URL in sitemap')
        file = (url[len(ORIGIN):] or 'index') + '.html'
        if file in result:
            raise ValueError('Duplicate page in sitemap')
        result[file] = url
    if not result:
        raise ValueError('Empty sitemap')
    return result


def delta(old, new, changed, initial=False):
    urls = set(old.values()) ^ set(new.values())
    urls.update(new[f] for f in changed if f in new)
    if initial:
        urls.update(set(new.values()) & {ORIGIN + path for path in INITIAL})
    return sorted(urls)


def read_live(path):
    with urlopen(Request(ORIGIN + path, headers=HEADERS), timeout=15) as response:
        if response.url != ORIGIN + path:
            raise ValueError('Unexpected redirect: ' + path)
        return response.read()


def normalized(data):
    # Cloudflare rewrites mail links and injects scripts on production HTML.
    data = re.sub(rb'<script\b[^>]*>.*?</script>', b'', data, flags=re.S)
    data = re.sub(rb'<a [^>]*(?:mailto:|/cdn-cgi/l/email-protection)[^>]*>.*?</a>', b'', data, flags=re.S)
    return hashlib.sha256(b' '.join(data.split())).digest()


def wait_for_site(urls, current, key, xml):
    # Same-day changes can leave lastmod and the sitemap byte-for-byte unchanged.
    paths = [f for f, url in current.items() if url in urls]
    checks = [(KEY, key), (MAP, xml.strip())]
    if paths:
        checks.append((current[paths[0]][len(ORIGIN):], (DIST/paths[0]).read_bytes()))
    deadline = time.monotonic() + 540
    for path, expected in checks:
        while True:
            try:
                if normalized(read_live(path)) == normalized(expected):
                    break
            except (URLError, TimeoutError, ConnectionError) as error:
                print('Waiting for deployment:', error, flush=True)
            if time.monotonic() >= deadline:
                raise RuntimeError('Could not confirm production deployment: /' + path)
            time.sleep(12)


def notify(urls, key):
    payload = {'host': HOST, 'key': key, 'keyLocation': ORIGIN+KEY, 'urlList': urls}
    req = Request(ENDPOINT, data=json.dumps(payload).encode(),
                  headers={**HEADERS, 'Content-Type':'application/json; charset=utf-8'})
    for attempt in range(4):
        try:
            with urlopen(req, timeout=30) as response:
                if response.status not in (200, 202):
                    raise RuntimeError('Unexpected status: ' + str(response.status))
                return response.status
        except (URLError, TimeoutError, ConnectionError) as exc:
            if attempt == 3 or (isinstance(exc, HTTPError) and exc.code < 500):
                raise
            time.sleep(10 * 2**attempt)


def report(line):
    print(line, flush=True)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf8') as out:
            print(line, file=out)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('--send', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch('[0-9a-f]{40}', args.before):
        parser.error('Expected a full previous commit SHA')
    xml = (DIST/MAP).read_bytes()
    current = pages(xml)
    old = pages(git('show', args.before+':site/dist/'+MAP))
    changes = git('diff','--no-renames','--name-only',args.before,'HEAD','--','site/dist/').decode().splitlines()
    changed = {p.removeprefix('site/dist/') for p in changes}
    urls = delta(old, current, changed, KEY in changed and not git('ls-tree',args.before,'--','site/dist/'+KEY))
    report(f'IndexNow · {len(urls)} URL(s)')
    for url in urls:
        print(url)
    if not args.send or not urls:
        return
    key = (DIST/KEY).read_bytes()
    if not re.fullmatch(b'[0-9a-f]{32}',key):
        raise ValueError('Invalid IndexNow verification file')
    wait_for_site(urls,current,key,xml)
    for offset in range(0,len(urls),10000):
        batch = urls[offset:offset+10000]
        status = notify(batch,key.decode('ascii'))
        report(f'Bing received {len(batch)} URL(s) · HTTP {status}' +
               (' (key verification pending)' if status == 202 else ''))


if __name__ == '__main__':
    main()
