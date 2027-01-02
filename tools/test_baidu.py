import unittest
from unittest.mock import patch
import ssl
import baidu as bd


class BaiduTests(unittest.TestCase):
    def test_pairs(self):
        old = {'a.html':bd.ORIGIN+'a','removed.html':bd.ORIGIN+'removed'}
        new = {'a.html':bd.ORIGIN+'a','b.html':bd.ORIGIN+'b','b-en.html':bd.ORIGIN+'b-en'}
        self.assertEqual(bd.new_urls(old,new),[bd.ORIGIN+'b',bd.ORIGIN+'b-en'])
        self.assertEqual(bd.new_urls(new,new),[])

    @patch('baidu.HTTPSConnection')
    def test_request(self,conn):
        c = conn.return_value
        r = c.getresponse.return_value
        r.status = 200
        r.read.return_value = b'{"success":2,"remain":8}'
        with patch('baidu.report') as report:
            bd.submit([bd.ORIGIN+'b',bd.ORIGIN+'b-en'],'0'*16)
            report.assert_called_once_with('Baidu accepted 2/2 URLs, remaining quota 8')
        self.assertEqual(c.request.call_args.kwargs['body'],b'https://gaojie20.com/b\nhttps://gaojie20.com/b-en')
        self.assertEqual(conn.call_args.args[0],'data.zz.baidu.com')
        self.assertTrue(conn.call_args.kwargs['context'].check_hostname)

    @patch('baidu.HTTPSConnection')
    def test_fail_closed(self,conn):
        c = conn.return_value
        c.connect.side_effect = ssl.SSLCertVerificationError()
        with self.assertRaisesRegex(RuntimeError,'No token transmitted'):
            bd.submit([bd.ORIGIN],'0'*16)
        c.request.assert_not_called()

    @patch('baidu.HTTPSConnection')
    def test_no_redirect_or_token_in_errors(self,conn):
        c = conn.return_value
        c.getresponse.return_value.status = 302
        with self.assertRaises(RuntimeError) as error:
            bd.submit([bd.ORIGIN],'0'*16)
        self.assertNotIn('0'*16,str(error.exception))
        c.request.assert_called_once()

    @patch('baidu.HTTPSConnection')
    def test_reject_other_domains(self,conn):
        with self.assertRaises(ValueError):
            bd.submit(['https://example.org/'],'0'*16)
        conn.assert_not_called()
