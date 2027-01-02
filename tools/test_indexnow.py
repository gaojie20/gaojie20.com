import unittest
from unittest.mock import patch
import json
import indexnow as ix


class IndexNowTests(unittest.TestCase):
    def setUp(self):
        self.data = ix.pages((ix.DIST/ix.MAP).read_bytes())

    def test_only_published_urls(self):
        self.assertEqual(ix.delta(self.data, self.data, ['sitemap.xml','robots.txt',
            'BingSiteAuth.xml','googleabc.html','assets/private.csv','indexnow-key.txt']), [])
        self.assertEqual(ix.delta(self.data, self.data, ['index.html','about-en.html']),
                         [ix.ORIGIN, ix.ORIGIN+'about-en'])
        self.assertEqual(ix.delta(self.data, self.data, [], True), sorted(ix.ORIGIN+x for x in ix.INITIAL))

    def test_moves_and_removals(self):
        old = {'past.html':ix.ORIGIN+'past', **self.data}
        new = {'new.html':ix.ORIGIN+'new', **self.data}
        self.assertEqual(ix.delta(old,new,['new.html','past.html']),[ix.ORIGIN+'new',ix.ORIGIN+'past'])

    def test_reject_unrelated_urls(self):
        with self.assertRaises(ValueError):
            ix.pages((ix.DIST/ix.MAP).read_bytes().replace(b'https://gaojie20.com/',b'https://example.org/'))

    def test_key_file(self):
        self.assertEqual((ix.DIST/ix.KEY).read_bytes(),(ix.DIST.parent/'public'/ix.KEY).read_bytes())

    @patch('indexnow.urlopen')
    def test_post(self,open_url):
        open_url.return_value.__enter__.return_value.status=202
        self.assertEqual(ix.notify([ix.ORIGIN],'0'*32),202)
        req = open_url.call_args.args[0]
        self.assertEqual(req.full_url,'https://www.bing.com/indexnow')
        self.assertEqual(json.loads(req.data),dict(host='gaojie20.com',key='0'*32,
                keyLocation=ix.ORIGIN+ix.KEY,urlList=[ix.ORIGIN]))

    @patch('indexnow.urlopen')
    def test_quota_not_retried(self,open_url):
        open_url.side_effect=ix.HTTPError(ix.ENDPOINT,429,'Rate limited',None,None)
        with self.assertRaises(ix.HTTPError):
            ix.notify([ix.ORIGIN],'0'*32)
        open_url.assert_called_once()
