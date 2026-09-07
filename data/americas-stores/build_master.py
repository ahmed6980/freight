#!/usr/bin/env python3
"""Join Loyverse catalogue/inventory/receipts with WooCommerce catalogue into one per-SKU master table."""
import json, csv, re, html, datetime as dt, collections, os
D = os.path.dirname(os.path.abspath(__file__))
LV = os.path.join(D, '..', 'loyverse'); WC = os.path.join(D, '..', 'woocommerce')
J = lambda p: json.load(open(p))
items = J(f'{LV}/items.json'); inv = J(f'{LV}/inventory.json')
cats = {c['id']: c['name'] for c in J(f'{LV}/categories.json')}
sups = {s['id']: s['name'] for s in J(f'{LV}/suppliers.json')}
rec = J(f'{LV}/receipts_since_2026-05-01.json')
wp = J(f'{WC}/products.json'); wcats = {c['id']: c for c in J(f'{WC}/categories.json')}

TODAY = dt.datetime(2026, 9, 7, 23, 59, 59, tzinfo=dt.timezone.utc)
W60_0 = dt.datetime(2026, 7, 9, tzinfo=dt.timezone.utc)
FULL_0 = dt.datetime(2026, 5, 4, tzinfo=dt.timezone.utc)   # first receipt available
EXPIRY_RE = re.compile(r'^\d{1,4}/\d{1,4}$')

invmap = {x['variant_id']: x['in_stock'] for x in inv}
clean = lambda s: html.unescape(s or '').replace('’', "'").strip()

# WooCommerce by SKU
woo = {}
for p in wp:
    parent = sub = ''
    for c in p['categories']:
        wc = wcats.get(c['id'])
        if wc and wc['parent'] == 0: parent = clean(wc['name'])
        elif wc: sub = clean(wc['name']); parent = parent or clean(wcats[wc['parent']]['name'])
    woo[p['sku']] = dict(woo_id=p['id'], woo_name=clean(p['name']), woo_in_stock=p['is_in_stock'],
                         woo_price=float(p['prices']['price']), woo_regular=float(p['prices']['regular_price']),
                         woo_parent=parent, woo_sub=sub, woo_images=len(p['images']), woo_url=p['permalink'],
                         woo_desc_len=len(p['description'] or ''))

# sales aggregation per variant
S = collections.defaultdict(lambda: dict(u60=0, r60=0.0, uall=0, rall=0.0, refunds=0, first=None, last=None, rcpts60=0, days60=set(), cogs60=0.0, u_may=0, u_jun=0, u_jul=0, u_aug=0, u_sep=0, web=0))
for r in rec:
    d = dt.datetime.fromisoformat(r['receipt_date'].replace('Z', '+00:00'))
    sign = -1 if r['receipt_type'] == 'REFUND' else 1
    for l in r['line_items']:
        s = S[l['variant_id']]
        q = l['quantity'] * sign
        if sign < 0: s['refunds'] += l['quantity']
        s['uall'] += q; s['rall'] += l['total_money'] * sign
        m = d.month
        key = {5: 'u_may', 6: 'u_jun', 7: 'u_jul', 8: 'u_aug', 9: 'u_sep'}.get(m)
        if key: s[key] += q
        if r['source'] != 'point of sale': s['web'] += q
        if W60_0 <= d <= TODAY:
            s['u60'] += q; s['r60'] += l['total_money'] * sign; s['cogs60'] += (l.get('cost_total') or 0) * sign
            if sign > 0: s['rcpts60'] += 1; s['days60'].add(d.date())
        if sign > 0:
            if s['first'] is None or d < s['first']: s['first'] = d
            if s['last'] is None or d > s['last']: s['last'] = d

rows = []
for it in items:
    v = it['variants'][0]
    cat = cats.get(it['category_id'], '')
    s = S.get(v['variant_id'], {})
    stock = invmap.get(v['variant_id'])
    st = v['stores'][0] if v['stores'] else {}
    w = woo.get(v['sku'], {})
    last = s.get('last'); first = s.get('first')
    # stock-out adjusted daily rate over the 60-day window: if stock <= 0 now, assume sold-out since last sale
    u60 = s.get('u60', 0)
    if stock is not None and stock <= 0 and last and last >= W60_0:
        active_days = max((last - max(W60_0, first or W60_0)).days + 1, 7)
    elif first and first > W60_0:
        active_days = max((TODAY - first).days + 1, 7)
    else:
        active_days = 61
    rate_adj = u60 / active_days if u60 > 0 else 0.0
    rows.append(dict(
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
        u_may=s.get('u_may', 0), u_jun=s.get('u_jun', 0), u_jul=s.get('u_jul', 0), u_aug=s.get('u_aug', 0), u_sep=s.get('u_sep', 0),
        first_sale=first.date().isoformat() if first else '', last_sale=last.date().isoformat() if last else '',
        active_days=active_days, rate_adj=round(rate_adj, 4), rate_raw=round(u60 / 61, 4),
        **{k: w.get(k, '') for k in ('woo_id', 'woo_name', 'woo_in_stock', 'woo_price', 'woo_regular', 'woo_parent', 'woo_sub', 'woo_images', 'woo_url', 'woo_desc_len')}
    ))

# receipts referencing variants not in the catalogue
known = {v['variant_id'] for it in items for v in it['variants']}
orphans = collections.Counter((l['sku'], l['item_name']) for r in rec for l in r['line_items'] if l['variant_id'] not in known)
json.dump(rows, open(f'{D}/master.json', 'w'), indent=1, ensure_ascii=False)
with open(f'{D}/master.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter='|'); wr.writeheader(); wr.writerows(rows)
print('rows', len(rows), 'orphan receipt lines', dict(orphans))
print('woo skus not in loyverse', [s for s in woo if s not in {r['sku'] for r in rows}])
