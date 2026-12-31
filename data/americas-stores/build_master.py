#!/usr/bin/env python3
"""Join Loyverse catalogue/inventory/receipts with the WooCommerce catalogue into one per-SKU master table.

Usage: python3 storectl.py run --date YYYY-MM-DD --only build
(also: python3 build_master.py --date YYYY-MM-DD)
"""
from __future__ import annotations

import collections
import datetime as dt
import html
import re
import sys

from storelib import read_json, write_csv, write_json

EXPIRY_RE = re.compile(r'^\d{1,4}/\d{1,4}$')    # Loyverse categories that are really expiry months


def clean(s):
    return html.unescape(s or '').replace('’', "'").strip()


def build(run):
    """Return (rows, diagnostics). Rows keep the exact field order of the 7 September master table."""
    d = run.derived
    items = read_json(run.src('loyverse', 'items'))
    inv = read_json(run.src('loyverse', 'inventory'))
    cats = {c['id']: c['name'] for c in read_json(run.src('loyverse', 'categories'))}
    sups = {s['id']: s['name'] for s in read_json(run.src('loyverse', 'suppliers'))}
    rec = run.receipts()
    wp = read_json(run.src('woocommerce', 'products'))
    wcats = {c['id']: c for c in read_json(run.src('woocommerce', 'categories'))}

    TODAY, W0 = d['today_end'], d['window_start_dt']
    window_days = d['window_days']
    min_active = int(run.model.get('min_active_days', 7))
    month_of = {ym: key for ym, key in d['months']}
    month_keys = [key for _, key in d['months']]

    invmap = {x['variant_id']: x['in_stock'] for x in inv}

    woo = {}
    for p in wp:
        parent = sub = ''
        for c in p['categories']:
            wc = wcats.get(c['id'])
            if wc and wc['parent'] == 0:
                parent = clean(wc['name'])
            elif wc:
                sub = clean(wc['name'])
                parent = parent or clean(wcats[wc['parent']]['name'])
        woo[p['sku']] = dict(woo_id=p['id'], woo_name=clean(p['name']), woo_in_stock=p['is_in_stock'],
                             woo_price=float(p['prices']['price']), woo_regular=float(p['prices']['regular_price']),
                             woo_parent=parent, woo_sub=sub, woo_images=len(p['images']), woo_url=p['permalink'],
                             woo_desc_len=len(p['description'] or ''))

    def blank():
        b = dict(u60=0, r60=0.0, uall=0, rall=0.0, refunds=0, first=None, last=None, rcpts60=0, days60=set(), cogs60=0.0, web=0)
        b.update({k: 0 for k in month_keys})
        return b

    S = collections.defaultdict(blank)
    for r in rec:
        t = dt.datetime.fromisoformat(r['receipt_date'].replace('Z', '+00:00'))
        sign = -1 if r['receipt_type'] == 'REFUND' else 1
        for li in r['line_items']:
            s = S[li['variant_id']]
            q = li['quantity'] * sign
            if sign < 0:
                s['refunds'] += li['quantity']
            s['uall'] += q
            s['rall'] += li['total_money'] * sign
            key = month_of.get((t.year, t.month))
            if key:
                s[key] += q
            if r['source'] != 'point of sale':
                s['web'] += q
            if W0 <= t <= TODAY:
                s['u60'] += q
                s['r60'] += li['total_money'] * sign
                s['cogs60'] += (li.get('cost_total') or 0) * sign
                if sign > 0:
                    s['rcpts60'] += 1
                    s['days60'].add(t.date())
            if sign > 0:
                if s['first'] is None or t < s['first']:
                    s['first'] = t
                if s['last'] is None or t > s['last']:
                    s['last'] = t

    rows = []
    for it in items:
        v = it['variants'][0]
        cat = cats.get(it['category_id'], '')
        s = S.get(v['variant_id'], {})
        stock = invmap.get(v['variant_id'])
        st = v['stores'][0] if v['stores'] else {}
        w = woo.get(v['sku'], {})
        last, first = s.get('last'), s.get('first')
        # stock-out adjusted daily rate over the window: if stock <= 0 now, assume sold out since last sale
        u60 = s.get('u60', 0)
        if stock is not None and stock <= 0 and last and last >= W0:
            active_days = max((last - max(W0, first or W0)).days + 1, min_active)
        elif first and first > W0:
            active_days = max((TODAY - first).days + 1, min_active)
        else:
            active_days = window_days
        rate_adj = u60 / active_days if u60 > 0 else 0.0
        row = dict(
            sku=v['sku'], name=clean(it['item_name']), barcode=v.get('barcode') or '',
            lv_category=cat if cat and not EXPIRY_RE.match(cat) else '',
            expiry_tag=cat if cat and EXPIRY_RE.match(cat) else '',
            supplier=sups.get(it['primary_supplier_id'], ''),
            cost_mru=v.get('cost'), price_mru=v.get('default_price'),
            available_for_sale=st.get('available_for_sale'), track_stock=it['track_stock'],
            in_stock=stock, low_stock=st.get('low_stock'), optimal_stock=st.get('optimal_stock'),
            created=it['created_at'][:10], updated=it['updated_at'][:10],
            u60=u60, r60=s.get('r60', 0.0), cogs60=s.get('cogs60', 0.0), rcpts60=s.get('rcpts60', 0), days60=len(s.get('days60', ())),
            uall=s.get('uall', 0), rall=s.get('rall', 0.0), refunds=s.get('refunds', 0), web_units=s.get('web', 0),
        )
        row.update({k: s.get(k, 0) for k in month_keys})
        row.update(
            first_sale=first.date().isoformat() if first else '', last_sale=last.date().isoformat() if last else '',
            active_days=active_days, rate_adj=round(rate_adj, 4), rate_raw=round(u60 / window_days, 4),
            **{k: w.get(k, '') for k in ('woo_id', 'woo_name', 'woo_in_stock', 'woo_price', 'woo_regular', 'woo_parent', 'woo_sub', 'woo_images', 'woo_url', 'woo_desc_len')}
        )
        rows.append(row)

    known = {v['variant_id'] for it in items for v in it['variants']}
    orphans = collections.Counter((li['sku'], li['item_name']) for r in rec for li in r['line_items'] if li['variant_id'] not in known)
    skus = {r['sku'] for r in rows}
    diag = dict(rows=len(rows), orphan_receipt_lines={f'{k[0]} {k[1]}': n for k, n in orphans.items()},
                woo_skus_not_in_loyverse=[s for s in woo if s not in skus])
    return rows, diag


def write(run, rows):
    write_json(run.model_path('master.json'), rows)
    write_csv(run.model_path('master.csv'), rows, list(rows[0].keys()))


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['run', *sys.argv[1:], '--only', 'build']))
