#!/usr/bin/env python3
"""Read-only WooCommerce Store API pull (public, no auth) into data/woocommerce/<date>/.

Usage: python3 storectl.py fetch --date YYYY-MM-DD --source woocommerce
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys

from storelib import ROOT, UTC, rel, write_json
from storenet import ReadOnlyClient, Snapshot

BASE = 'https://americasstores.com/wp-json/wc/store/v1'
HEADERS = {'Accept': 'application/json', 'User-Agent': 'americas-stores-audit/1.0'}


def _pages(client, path, log=None, label='items'):
    rows, page = [], 1
    while True:
        batch, hdr = client.get(path, {'per_page': 100, 'page': page})
        rows.extend(batch)
        total = int(hdr.get('X-WP-TotalPages', hdr.get('x-wp-totalpages', 1)) or 1)
        if log:
            log(f'  {label} page {page}/{total}: {len(rows)}')
        if page >= total or not batch:
            return rows
        page += 1


def _digest(obj):
    b = json.dumps(obj, ensure_ascii=False, indent=1).encode('utf-8')
    return hashlib.sha256(b).hexdigest(), len(b)


def fetch(date, *, out_dir=None, opener=None, sleep=None, log=print):
    date = dt.date.fromisoformat(str(date))
    kw = {'opener': opener} if opener else {}
    if sleep:
        kw['sleep'] = sleep
    client = ReadOnlyClient(BASE, HEADERS, **kw)
    final = out_dir or (ROOT / 'data' / 'woocommerce' / date.isoformat())
    started = dt.datetime.now(UTC)
    files = {}
    with Snapshot(final) as snap:
        products = _pages(client, '/products', log, 'products')
        cats = _pages(client, '/products/categories', log, 'categories')
        variations = []
        for p in products:
            for vid in p.get('variations') or []:
                variations.append(client.get(f"/products/{int(vid['id'] if isinstance(vid, dict) else vid)}")[0])
        for name, obj in (('products', products), ('categories', cats), ('variations', variations)):
            write_json(snap.path(f'{name}.json'), obj)
            sha, size = _digest(obj)
            files[f'{name}.json'] = dict(rows=len(obj), sha256=sha, bytes=size)
        manifest = dict(system='woocommerce', base=BASE, run_date=date.isoformat(), pulled_utc=started.strftime('%Y-%m-%dT%H:%M:%SZ'),
                        requests=client.requests, read_only='GET only', in_stock=sum(1 for p in products if p.get('is_in_stock')),
                        files=files)
        write_json(snap.path('manifest.json'), manifest)
    if log:
        log(f"woocommerce: {len(products)} products ({manifest['in_stock']} in stock), {len(cats)} categories -> {rel(final)}/")
    return manifest


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['fetch', *sys.argv[1:], '--source', 'woocommerce']))
