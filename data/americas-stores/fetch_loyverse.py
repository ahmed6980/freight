#!/usr/bin/env python3
"""Read-only Loyverse pull into data/loyverse/<date>/ (GET only).

The token is read from the LOYVERSE_TOKEN environment variable on the owner's computer, or injected by the
cloud network proxy (auth 'proxy'); it is never written to disk, logged or put in an error message.

Usage: python3 storectl.py fetch --date YYYY-MM-DD --source loyverse [--auth auto|env|proxy]
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys

from storelib import ROOT, UTC, rel, write_json
from storenet import ReadOnlyClient, Snapshot, resolve_token

BASE = 'https://api.loyverse.com/v1.0'
ENDPOINTS = [  # (file name, path, list key or None for a single object)
    ('merchant', '/merchant', None),
    ('stores', '/stores', 'stores'),
    ('categories', '/categories', 'categories'),
    ('suppliers', '/suppliers', 'suppliers'),
    ('payment_types', '/payment_types', 'payment_types'),
    ('items', '/items', 'items'),
    ('inventory', '/inventory', 'inventory_levels'),
]


def paged(client, path, key, params=None, log=None):
    params = dict(params or {})
    params['limit'] = 250
    rows, cursor = [], None
    while True:
        p = dict(params)
        if cursor:
            p['cursor'] = cursor
        data, _ = client.get(path, p)
        rows.extend(data.get(key, []))
        cursor = data.get('cursor')
        if log:
            log(f'  {path}: {len(rows)} rows')
        if not cursor:
            return rows


def _digest(obj):
    b = json.dumps(obj, ensure_ascii=False, indent=1).encode('utf-8')
    return hashlib.sha256(b).hexdigest(), len(b)


def fetch(date, since, *, auth='auto', out_dir=None, opener=None, sleep=None, log=print):
    """Pull everything for run date `date`; receipts from `since` 00:00Z to `date` 23:59:59Z. Return the manifest."""
    date = dt.date.fromisoformat(str(date))
    since = dt.date.fromisoformat(str(since))
    token = resolve_token(auth)
    kw = {'opener': opener} if opener else {}
    if sleep:
        kw['sleep'] = sleep
    client = ReadOnlyClient(BASE, {'Authorization': 'Bearer ' + token, 'Accept': 'application/json'}, **kw)
    del token
    final = out_dir or (ROOT / 'data' / 'loyverse' / date.isoformat())
    started = dt.datetime.now(UTC)
    files = {}
    with Snapshot(final) as snap:
        for name, path, key in ENDPOINTS:
            obj = client.get(path)[0] if key is None else paged(client, path, key, log=log)
            write_json(snap.path(f'{name}.json'), obj)
            sha, size = _digest(obj)
            files[f'{name}.json'] = dict(rows=1 if key is None else len(obj), sha256=sha, bytes=size)
        window = {'created_at_min': f'{since.isoformat()}T00:00:00.000Z', 'created_at_max': f'{date.isoformat()}T23:59:59.999Z'}
        rec = paged(client, '/receipts', 'receipts', window, log=log)
        write_json(snap.path('receipts.json'), rec)
        sha, size = _digest(rec)
        files['receipts.json'] = dict(rows=len(rec), sha256=sha, bytes=size)
        last = max((r['receipt_date'] for r in rec), default=None)
        manifest = dict(system='loyverse', base=BASE, run_date=date.isoformat(), receipts_since=since.isoformat(),
                        receipts_until=date.isoformat(), last_receipt=last, pulled_utc=started.strftime('%Y-%m-%dT%H:%M:%SZ'),
                        requests=client.requests, auth=auth if auth != 'auto' else 'auto', read_only='GET only', files=files)
        write_json(snap.path('manifest.json'), manifest)
    if log:
        log(f"loyverse: {files['items.json']['rows']} items, {files['inventory.json']['rows']} stock levels, "
            f"{files['receipts.json']['rows']} receipts ({since} to {date}) -> {rel(final)}/")
    return manifest


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['fetch', *sys.argv[1:], '--source', 'loyverse']))
