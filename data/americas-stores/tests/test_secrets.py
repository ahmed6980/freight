"""Fetch safety: GET only, allowed host only, token never written; exit codes for auth and network failures."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fetch_loyverse  # noqa: E402
import fetch_woocommerce  # noqa: E402
import storectl  # noqa: E402
import storelib as L  # noqa: E402
import storenet  # noqa: E402

TOKEN = 'sk-test-0123456789abcdef'


class Resp(io.BytesIO):
    def __init__(self, obj, headers=None):
        super().__init__(json.dumps(obj).encode())
        self.headers = headers or {}


class FakeLoyverse:
    """Two pages of items, one page of everything else, receipts honouring the date window."""

    def __init__(self):
        self.calls = []

    def __call__(self, req, timeout=None):
        self.calls.append(req)
        u = urllib.parse.urlsplit(req.full_url)
        q = dict(urllib.parse.parse_qsl(u.query))
        path = u.path.replace('/v1.0', '')
        if path == '/merchant':
            return Resp({'id': 'm1', 'business_name': 'Test'})
        key = {'/stores': 'stores', '/categories': 'categories', '/suppliers': 'suppliers', '/payment_types': 'payment_types',
               '/items': 'items', '/inventory': 'inventory_levels', '/receipts': 'receipts'}[path]
        if path == '/items' and 'cursor' not in q:
            return Resp({key: [{'id': 'a'}], 'cursor': 'next'})
        if path == '/receipts':
            return Resp({key: [{'receipt_date': '2026-11-20T10:00:00.000Z', 'window': [q['created_at_min'], q['created_at_max']]}]})
        return Resp({key: [{'id': 'b'}]})


class FetchSafety(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_loyverse_get_only_and_token_never_written(self):
        fake = FakeLoyverse()
        with mock.patch.dict(os.environ, {'LOYVERSE_TOKEN': TOKEN}):
            m = fetch_loyverse.fetch('2026-11-26', '2026-06-01', auth='env', out_dir=self.tmp / '2026-11-26', opener=fake, log=None)
        self.assertTrue(fake.calls)
        for req in fake.calls:
            self.assertEqual(req.get_method(), 'GET')
            self.assertEqual(urllib.parse.urlsplit(req.full_url).hostname, 'api.loyverse.com')
            self.assertEqual(req.headers.get('Authorization'), 'Bearer ' + TOKEN)
        final = self.tmp / '2026-11-26'
        names = sorted(p.name for p in final.iterdir())
        self.assertEqual(names, sorted(['merchant.json', 'stores.json', 'categories.json', 'suppliers.json', 'payment_types.json',
                                        'items.json', 'inventory.json', 'receipts.json', 'manifest.json']))
        for p in final.iterdir():
            self.assertNotIn(TOKEN, p.read_text(encoding='utf-8'))
            self.assertNotIn('Bearer', p.read_text(encoding='utf-8'))
        self.assertFalse((self.tmp / '.2026-11-26.partial').exists())
        self.assertEqual(m['files']['items.json']['rows'], 2)
        rec = L.read_json(final / 'receipts.json')
        self.assertEqual(rec[0]['window'], ['2026-06-01T00:00:00.000Z', '2026-11-26T23:59:59.999Z'])

    def test_proxy_mode_sends_placeholder(self):
        fake = FakeLoyverse()
        with mock.patch.dict(os.environ, {'CLAUDE_CODE_REMOTE': 'true'}, clear=False):
            os.environ.pop('LOYVERSE_TOKEN', None)
            fetch_loyverse.fetch('2026-11-26', '2026-06-01', auth='auto', out_dir=self.tmp / 'x', opener=fake, log=None)
        self.assertEqual(fake.calls[0].headers.get('Authorization'), 'Bearer ' + storenet.PROXY_PLACEHOLDER)

    def test_no_token_locally_is_exit_2(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(L.StoreError) as cm:
                storenet.resolve_token('auto')
        self.assertEqual(cm.exception.code, 2)

    def test_refused_token_is_exit_3_and_message_has_no_token(self):
        def refuse(req, timeout=None):
            raise urllib.error.HTTPError(req.full_url, 401, 'Unauthorized', {}, None)
        with mock.patch.dict(os.environ, {'LOYVERSE_TOKEN': TOKEN}):
            with self.assertRaises(L.StoreError) as cm:
                fetch_loyverse.fetch('2026-11-26', '2026-06-01', auth='env', out_dir=self.tmp / 'y', opener=refuse, log=None)
        self.assertEqual(cm.exception.code, 3)
        self.assertNotIn(TOKEN, str(cm.exception))
        self.assertFalse((self.tmp / 'y').exists())
        self.assertFalse((self.tmp / '.y.partial').exists())

    def test_proxy_block_is_exit_4(self):
        def block(req, timeout=None):
            raise urllib.error.URLError('Tunnel connection failed: 403 Forbidden')
        with self.assertRaises(L.StoreError) as cm:
            fetch_woocommerce.fetch('2026-11-26', out_dir=self.tmp / 'w', opener=block, log=None)
        self.assertEqual(cm.exception.code, 4)

    def test_retry_then_success(self):
        state = {'n': 0}

        def flaky(req, timeout=None):
            state['n'] += 1
            if state['n'] == 1:
                raise urllib.error.HTTPError(req.full_url, 503, 'busy', {'Retry-After': '1'}, None)
            return Resp([], {'X-WP-TotalPages': '1'})
        slept = []
        fetch_woocommerce.fetch('2026-11-26', out_dir=self.tmp / 'r', opener=flaky, sleep=slept.append, log=None)
        self.assertEqual(slept, [1])

    def test_client_refuses_other_hosts_and_methods(self):
        c = storenet.ReadOnlyClient('https://api.loyverse.com/v1.0')
        for bad in ('//evil.example/x', '/../x', 'items'):
            with self.assertRaises(ValueError):
                c.url(bad)
        with self.assertRaises(ValueError):
            storenet.ReadOnlyClient('http://api.loyverse.com/v1.0')

    def test_check_secrets_detects_tokens(self):
        f = self.tmp / 'leak.md'
        f.write_text('curl -H "Authorization: Bearer ' + TOKEN + '"\napi_key = "' + '0123456789abcdef' * 2 + '"\nBearer proxy-injected\n', encoding='utf-8')
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            code = storectl.main(['check-secrets', str(f)])
        self.assertEqual(code, 1)
        self.assertEqual(buf.getvalue().count('SECRET?'), 2)
        self.assertNotIn(TOKEN, buf.getvalue())


if __name__ == '__main__':
    unittest.main()
