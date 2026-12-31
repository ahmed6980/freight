#!/usr/bin/env python3
"""What changed since the previous run: website listings and stock flags, Loyverse catalogue, stock, prices,
expiry tags, sales since the last run, whether the last purchase arrived, and how the last forecast did.

Usage: python3 storectl.py run --date YYYY-MM-DD --only delta
"""
from __future__ import annotations

import collections
import html
import re
import sys

from storelib import fmt_day, list_runs, load_run, read_json

TOP = 12


def _norm(name):
    return re.sub(r'[^a-z0-9]', '', html.unescape(name or '').lower())[:18]


def _web_index(products):
    return {p['id']: p for p in products}


def web_delta(cur, prev):
    C, P = _web_index(cur), _web_index(prev)
    added = [C[i] for i in C if i not in P]
    removed = [P[i] for i in P if i not in C]
    both = [i for i in C if i in P]
    went_out = [C[i] for i in both if P[i]['is_in_stock'] and not C[i]['is_in_stock']]
    came_back = [C[i] for i in both if not P[i]['is_in_stock'] and C[i]['is_in_stock']]
    price = [(C[i], P[i]['prices']['price'], C[i]['prices']['price']) for i in both if P[i]['prices']['price'] != C[i]['prices']['price']]
    count = lambda xs: (len(xs), sum(1 for p in xs if p['is_in_stock']))
    (nc, ic), (np_, ip) = count(cur), count(prev)
    return dict(products=(np_, nc), in_stock=(ip, ic), out_of_stock=(np_ - ip, nc - ic),
                availability=(round(100 * ip / np_, 1) if np_ else None, round(100 * ic / nc, 1) if nc else None),
                added=added, removed=removed, went_out=went_out, came_back=came_back, price=price,
                added_without_stock=[p for p in added if not p['is_in_stock']])


def store_delta(cur_run, prev_run, Mc, Mp, Fp):
    C, P = {x['sku']: x for x in Mc}, {x['sku']: x for x in Mp}
    out = {}
    out['added'] = [C[s] for s in C if s not in P]
    out['removed'] = [P[s] for s in P if s not in C]
    both = [s for s in C if s in P]
    out['renamed'] = [(P[s], C[s]) for s in both if _norm(P[s]['name']) != _norm(C[s]['name'])]
    stock = [(C[s], (P[s]['in_stock'] or 0), (C[s]['in_stock'] or 0)) for s in both]
    out['stock_up'] = sorted([t for t in stock if t[2] > t[1]], key=lambda t: t[1] - t[2])
    out['stock_down'] = sorted([t for t in stock if t[2] < t[1]], key=lambda t: t[2] - t[1])
    for f in ('price_mru', 'cost_mru', 'supplier', 'expiry_tag'):
        out[f] = [(C[s], P[s][f], C[s][f]) for s in both if P[s][f] != C[s][f]]
    # sales since the previous run (receipts after the previous run date)
    cut = prev_run.date.isoformat()
    rec = [r for r in cur_run.receipts() if r['receipt_date'][:10] > cut]
    units = collections.Counter()
    rev = 0.0
    for r in rec:
        sign = -1 if r['receipt_type'] == 'REFUND' else 1
        rev += sign * r['total_money']
        for li in r['line_items']:
            units[li['sku']] += sign * li['quantity']
    out['sales'] = dict(receipts=sum(1 for r in rec if r['receipt_type'] == 'SALE'), refunds=sum(1 for r in rec if r['receipt_type'] == 'REFUND'),
                        units=sum(units.values()), revenue_mru=rev, days=(cur_run.date - prev_run.date).days,
                        last_receipt=max((r['receipt_date'] for r in rec), default=None),
                        top=[(s, (C.get(s) or {}).get('name', s), q) for s, q in units.most_common(TOP)])
    # did the previous purchase arrive? funded lines whose stock rose
    if Fp:
        funded = [x for x in Fp if x.get('fund_qty')]
        rose = [x for x in funded if x['sku'] in C and (C[x['sku']]['in_stock'] or 0) > (x['stock'] or 0)]
        out['purchase'] = dict(funded=len(funded), rose=len(rose), not_risen=[x for x in funded if x not in rose][:TOP])
        urgent = [x for x in Fp if x['priority'] == 'URGENT' and not x.get('wholesale')]
        out_now = [x for x in urgent if x['sku'] in C and (C[x['sku']]['in_stock'] or 0) <= 0]
        ok = [x for x in Fp if x['priority'] in ('OK', 'MEDIUM') and (x['u60'] or 0) > 0 and not x.get('wholesale')]
        missed = [x for x in ok if x['sku'] in C and (C[x['sku']]['in_stock'] or 0) <= 0]
        out['forecast_check'] = dict(urgent=len(urgent), urgent_out_now=len(out_now), ok_lines=len(ok), ok_out_now=len(missed),
                                     missed=missed[:TOP])
    return out


def _md_table(head, rows):
    o = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    o += ['| ' + ' | '.join(str(c).replace('|', '/') for c in r) + ' |' for r in rows]
    return o


def previous_runs(run):
    d = run.date.isoformat()
    earlier = [r for r in list_runs() if r < d]
    full = [r for r in list_runs('full') if r < d]
    return (earlier[-1] if earlier else None), (full[-1] if full else None)


def delta(run, master=None):
    """Return (markdown, data). Compares with the latest earlier run (website) and the latest earlier full run (Loyverse)."""
    prev_any, prev_full = previous_runs(run)
    data = dict(run=run.date.isoformat(), previous_run=prev_any, previous_full_run=prev_full)
    L = [f"# America's Stores — what changed up to {fmt_day(run.date)}", '']
    if not prev_any:
        L += ['No earlier run to compare with.']
        return '\n'.join(L) + '\n', data
    pw = load_run(prev_any, need_receipts=False)
    cur_p = read_json(run.src('woocommerce', 'products'))
    prev_p = read_json(pw.src('woocommerce', 'products'))
    w = web_delta(cur_p, prev_p)
    data['web'] = dict(products=w['products'], in_stock=w['in_stock'], out_of_stock=w['out_of_stock'], availability=w['availability'],
                       added=len(w['added']), removed=len(w['removed']), went_out=len(w['went_out']), came_back=len(w['came_back']),
                       price_changes=len(w['price']), added_without_stock=len(w['added_without_stock']))
    L += [f'## Website since {fmt_day(pw.date)}', '']
    L += _md_table(['Measure', fmt_day(pw.date, 'short'), fmt_day(run.date, 'short'), 'Change'], [
        ['Products listed', w['products'][0], w['products'][1], f"{w['products'][1] - w['products'][0]:+d} ({len(w['added'])} added, {len(w['removed'])} removed)"],
        ['In stock', f"{w['in_stock'][0]} ({w['availability'][0]}%)", f"{w['in_stock'][1]} ({w['availability'][1]}%)", f"{w['in_stock'][1] - w['in_stock'][0]:+d}"],
        ['Out of stock', w['out_of_stock'][0], w['out_of_stock'][1], f"{w['out_of_stock'][1] - w['out_of_stock'][0]:+d}"],
    ])
    L += ['', f"{len(w['went_out'])} listings went out of stock and {len(w['came_back'])} came back; {len(w['price'])} prices changed; "
          f"{len(w['added_without_stock'])} new listings have no stock behind them.", '']
    if w['added_without_stock']:
        L += ['New listings without stock (publish a listing when the lot is received, not before):', '']
        L += _md_table(['ID', 'SKU', 'Product'], [[p['id'], p['sku'], html.unescape(p['name'])[:70]] for p in w['added_without_stock'][:TOP]])
        L += ['']
    if w['price']:
        L += _md_table(['SKU', 'Product', 'Was MRU', 'Now MRU'], [[p['sku'], html.unescape(p['name'])[:60], a, b] for p, a, b in w['price'][:TOP]])
        L += ['']
    if run.cfg.get('kind') == 'full' and prev_full:
        pf = load_run(prev_full, need_receipts=False)
        Mc = master if master is not None else read_json(run.model_path('master.json'))
        Mp = read_json(pf.model_path('master.json'))
        fp_path = pf.model_path('forecast.json')
        Fp = read_json(fp_path) if fp_path.is_file() else None
        s = store_delta(run, pf, Mc, Mp, Fp)
        sales = s['sales']
        data['store'] = dict(added=len(s['added']), removed=len(s['removed']), renamed=len(s['renamed']), stock_up=len(s['stock_up']),
                             stock_down=len(s['stock_down']), price_changes=len(s['price_mru']), cost_changes=len(s['cost_mru']),
                             supplier_changes=len(s['supplier']), expiry_tag_changes=len(s['expiry_tag']),
                             sales={k: v for k, v in sales.items() if k != 'top'}, purchase=({k: v for k, v in s['purchase'].items() if k != 'not_risen'} if 'purchase' in s else None),
                             forecast_check=({k: v for k, v in s['forecast_check'].items() if k != 'missed'} if 'forecast_check' in s else None))
        L += [f'## Store (Loyverse) since {fmt_day(pf.date)}', '']
        L += [f"Sales since {fmt_day(pf.date)} ({sales['days']} days): {sales['receipts']} receipts, {sales['units']:,} units, "
              f"{sales['revenue_mru']:,.0f} MRU; last receipt {sales['last_receipt'][:10] if sales['last_receipt'] else 'none'}.", '']
        if sales['top']:
            L += _md_table(['SKU', 'Product', 'Units since last run'], [[a, b[:60], q] for a, b, q in sales['top']]) + ['']
        if 'purchase' in s:
            pu = s['purchase']
            L += [f"Last purchase: {pu['rose']} of {pu['funded']} funded lines now show more stock than on {fmt_day(pf.date)}"
                  + (" — the goods look received." if pu['funded'] and pu['rose'] >= pu['funded'] * 0.6 else
                     " — most funded lines have not risen: ask whether the purchase arrived and was received in Loyverse."), '']
            if pu['not_risen']:
                L += _md_table(['SKU', 'Product', 'Funded', 'Stock then', 'Stock now'],
                               [[x['sku'], x['name'][:50], x['fund_qty'], x['stock'], ({y['sku']: y for y in Mc}.get(x['sku']) or {}).get('in_stock', '—')] for x in pu['not_risen']]) + ['']
        if 'forecast_check' in s:
            fc = s['forecast_check']
            L += [f"Forecast check: {fc['urgent_out_now']} of {fc['urgent']} lines called URGENT are at zero now; "
                  f"{fc['ok_out_now']} of {fc['ok_lines']} selling lines called OK or MEDIUM ran out (missed calls).", '']
            if fc['missed']:
                L += _md_table(['SKU', 'Product', 'Called', 'Days cover then'], [[x['sku'], x['name'][:50], x['priority'], x['days_cover']] for x in fc['missed']]) + ['']
        L += [f"Catalogue: {len(s['added'])} items added, {len(s['removed'])} removed; {len(s['price_mru'])} price, {len(s['cost_mru'])} cost, "
              f"{len(s['supplier'])} supplier and {len(s['expiry_tag'])} expiry-tag changes.", '']
        if s['renamed']:
            L += ['Same SKU, different product name (possible SKU reuse; history on these SKUs may mix two products):', '']
            L += _md_table(['SKU', 'Was', 'Now'], [[c['sku'], p['name'][:45], c['name'][:45]] for p, c in s['renamed'][:TOP]]) + ['']
        if s['stock_up']:
            L += ['Largest stock increases (receipts of goods):', '']
            L += _md_table(['SKU', 'Product', 'Then', 'Now'], [[x['sku'], x['name'][:50], a, b] for x, a, b in s['stock_up'][:TOP]]) + ['']
        if s['expiry_tag']:
            L += _md_table(['SKU', 'Product', 'Tag then', 'Tag now'], [[x['sku'], x['name'][:50], a or '—', b or '—'] for x, a, b in s['expiry_tag'][:TOP]]) + ['']
    elif run.cfg.get('kind') != 'full':
        L += ['Loyverse was not refreshed in this run, so stock, sales and the purchase list were not recalculated.', '']
    return '\n'.join(L) + '\n', data


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['run', *sys.argv[1:], '--only', 'delta']))
