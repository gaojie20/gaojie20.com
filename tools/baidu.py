"""Submit only newly published canonical URLs to Baidu's ordinary indexing API."""
from argparse import ArgumentParser
from http.client import HTTPSConnection, HTTPException
import json
import os
import re
import ssl
import time
from urllib.error import URLError
from urllib.parse import urlencode

from indexnow import DIST, MAP, ORIGIN, git, pages, report, normalized, read_live


API_HOST = 'data.zz.baidu.com'


def new_urls(previous, current):
    # A changed lastmod is not a new URL. Do not consume quota on repeat pushes.
    return sorted(set(current.values()) - set(previous.values()))


def wait_for_map(xml):
    for attempt in range(30):
        try:
            if normalized(read_live(MAP)) == normalized(xml):
                return
        except (URLError, TimeoutError, ConnectionError):
            pass
        if attempt < 29:
            time.sleep(10)
    raise RuntimeError('The new sitemap is not live; no URLs submitted')


def submit(urls, token):
    if not re.fullmatch(r'[A-Za-z0-9]{16}', token):
        raise ValueError('Check the Baidu ordinary indexing token')
    if not urls or any(not u.startswith(ORIGIN) or not re.fullmatch('[a-z0-9-]*', u[len(ORIGIN):]) for u in urls):
        raise ValueError('Expected public canonical URLs for this site')
    connection = HTTPSConnection(API_HOST, timeout=30, context=ssl.create_default_context())
    try:
        # No redirects or HTTP fallback. The token must never be included in logs.
        connection.connect()
        connection.request('POST','/urls?'+urlencode({'site':ORIGIN.rstrip('/'),'token':token}),
                           body='\n'.join(urls).encode('utf-8'),
                           headers={'Content-Type':'text/plain; charset=utf-8'})
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f'Baidu HTTP {response.status}; check site permissions and quota')
        result = json.loads(response.read(65536))
    except ssl.SSLCertVerificationError:
        raise RuntimeError('Baidu TLS certificate verification failed. No token transmitted.') from None
    except (OSError, HTTPException, ValueError):
        raise RuntimeError('Baidu request failed. Check the platform before retrying.') from None
    finally:
        connection.close()
    if not isinstance(result,dict) or type(result.get('success')) is not int:
        raise RuntimeError('Baidu did not confirm the submission')
    accepted = result['success']
    remaining = result.get('remain')
    report(f'Baidu accepted {accepted}/{len(urls)} URLs' +
           (f', remaining quota {remaining}' if type(remaining) is int else ''))
    if accepted != len(urls):
        raise RuntimeError('Incomplete submission. Review the Baidu report before retrying.')


def check_transport():
    # Test server identity without using credentials or submitting any URLs.
    connection = HTTPSConnection(API_HOST, timeout=15, context=ssl.create_default_context())
    try:
        connection.connect()
        report('Baidu API TLS verified from this runner (no credentials sent).')
    except ssl.SSLCertVerificationError:
        report('::warning::Baidu API TLS certificate invalid. Automatic submission unavailable.')
    except (OSError, HTTPException):
        report('::warning::Baidu API TLS connection unavailable from this runner.')
    finally:
        connection.close()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('--send', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch('[0-9a-f]{40}',args.before):
        parser.error('Expected previous commit SHA')
    xml = (DIST/MAP).read_bytes()
    previous = pages(git('show',args.before+':site/dist/'+MAP))
    urls = new_urls(previous, pages(xml))
    report(f'Baidu: {len(urls)} new canonical URLs')
    for url in urls:
        print(url)
    if not args.send:
        return
    token = os.environ.get('BAIDU_PUSH_TOKEN')
    if not token:
        report('::notice::Baidu API is inactive. No BAIDU_PUSH_TOKEN configured. No URLs submitted.')
        check_transport()
        return
    if not urls:
        return
    wait_for_map(xml)
    submit(urls,token)


if __name__ == '__main__':
    main()
