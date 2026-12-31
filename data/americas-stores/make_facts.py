#!/usr/bin/env python3
"""facts.json: every figure the report narrative and the phone summary may quote, in one small file (~30 KB).

Claude reads this instead of forecast.json (over 1 MB). The v2 report lint warns about any 3+ digit number
in the narrative that is not in this file or in the computed tables.
"""
from __future__ import annotations

import collections
import sys

from storelib import fmt_day, read_json

TOP = 15


def _w(x):
    return dict(rank=x.get('rank60'), sku=x['sku'], name=x['name'][:60], supplier=x['supplier'] or 'Unassigned', stock=x['stock'],
                incoming=x['incoming'], weekly=x['weekly'], days_cover=x['days_cover'], days_cover_on_hand=x.get('days_cover_on_hand'),
                shelf_gap=x.get('shelf_gap'), need=x['need'], priority=x['priority'], fund_qty=x['fund_qty'], fund_usd=x['fund_usd'],
                margin=x['margin'], note=x['note'])


def manifest(path):
    p = path.parent / 'manifest.json'
    return read_json(p) if p.is_file() else None


def facts(run, F, E, SM, master=None, expiry_stats=None, delta_data=None, questions=None):
    d = run.derived
    M = master if master is not None else read_json(run.model_path('master.json'))
    P = read_json(run.src('woocommerce', 'products'))
    rec = run.receipts()
    store = [x for x in F if not x['wholesale']]
    top = sorted([x for x in F if 'rank60' in x], key=lambda x: x['rank60'])
    lv_m, wc_m = manifest(run.src('loyverse', 'items')), manifest(run.src('woocommerce', 'products'))
    w0, d1 = d['window_start'].isoformat(), run.date.isoformat()
    sales = [r for r in rec if r['receipt_type'] == 'SALE' and w0 <= r['receipt_date'][:10] <= d1]
    rev = sum(r['total_money'] for r in sales)
    cogs = sum((li.get('cost_total') or 0) for r in sales for li in r['line_items'])
    no_cost_rev = sum(x['r60'] for x in F if not x['cost_mru'] and x['r60']) + sum(x['r60'] for x in M if x['sku'] in set(run.inputs.get('exclude') or []))
    months = collections.defaultdict(lambda: [0, 0.0, 0])
    for r in rec:
        if r['receipt_type'] == 'SALE':
            k = r['receipt_date'][:7]
            months[k][0] += 1
            months[k][1] += r['total_money']
            months[k][2] += sum(li['quantity'] for li in r['line_items'])
    h_arrive, h_next = d.get('h_arrive'), d.get('h_next')

    def out_before(x, days):
        if x.get('first_empty_day') is not None or 'first_empty_day' in x:
            fe = x.get('first_empty_day')
            return fe is not None and fe < days
        return x['stock'] + x['incoming'] < x['rate'] * days

    import make_order_pdfs
    by_sup = [dict(supplier=k, lines=len(rows), units=sum(r['qty'] for r in rows), usd=round(sum(r['line'] for r in rows), 2))
              for k, rows in make_order_pdfs.supplier_lists(run, F, E)]
    flag = []
    S = {x['sku']: x for x in F}
    for sku, f in (run.inputs.get('flagship') or {}).items():
        x = S.get(sku)
        if x:
            flag.append(dict(sku=sku, name=x['name'][:50], price=x['sell_price'], landed_margin=x['margin'], fund_qty=x['fund_qty'],
                             condition_active=(x['sell_price'] or 0) < (f.get('while_price_below') or float('inf')), note=f['note']))
    dead = [x for x in F if x['stock'] > 0 and x['uall'] == 0]
    over = [x for x in F if x['stock'] > 0 and x['rate'] > 0 and x['days_cover'] > 180 and not x['wholesale']]
    excl = set(run.inputs.get('exclude') or [])
    article = [x for x in M if x['sku'] in excl]
    res = dict(
        run=dict(date=d1, date_long=fmt_day(run.date), kind=run.cfg.get('kind'), previous_run=(delta_data or {}).get('previous_run'),
                 previous_full_run=(delta_data or {}).get('previous_full_run'),
                 loyverse_pulled=(lv_m or {}).get('pulled_utc'), website_pulled=(wc_m or {}).get('pulled_utc'),
                 last_receipt=max((r['receipt_date'] for r in rec), default='')[:10] or None,
                 receipts=len(rec), loyverse_items=len(M), website_products=len(P)),
        inputs=dict(budget_usd=run.inp('budget_usd'), landed_factor=run.inp('landed_factor'), fx_mru_per_usd=run.inp('fx_mru_per_usd'),
                    vessel=(run.inputs.get('this_purchase') or {}).get('vessel'), eta=d.get('this_eta').isoformat() if d.get('this_eta') else None,
                    next_eta=d.get('next_eta').isoformat() if d.get('next_eta') else None, safety_days=run.inp('safety_days'),
                    h_arrive=h_arrive, h_next=h_next, h_cover=d.get('h_cover'), cover_rule=run.model.get('cover_rule', 'legacy_combined'),
                    window=f"{fmt_day(d['window_start'])} to {fmt_day(run.date)}", window_days=d['window_days']),
        money=dict(SM, by_supplier=by_sup),
        sales=dict(receipts=len(sales), units=sum(li['quantity'] for r in sales for li in r['line_items']), revenue_mru=round(rev),
                   revenue_usd=round(rev / float(run.inp('fx_mru_per_usd')), 2), avg_basket_mru=round(rev / len(sales)) if sales else None,
                   recorded_margin_pct=round(100 * (rev - cogs) / rev) if rev else None,
                   margin_excl_no_cost_pct=round(100 * (rev - no_cost_rev - cogs) / (rev - no_cost_rev)) if rev - no_cost_rev > 0 else None,
                   by_month=[dict(month=k, receipts=v[0], revenue_mru=round(v[1]), units=v[2]) for k, v in sorted(months.items())],
                   top_revenue=[dict(sku=x['sku'], name=x['name'][:50], units=x['u60'], revenue_mru=round(x['r60'])) for x in sorted(F, key=lambda x: -x['r60'])[:10]]),
        stock=dict(lines_in_stock=sum(1 for x in F if x['stock'] > 0), units=sum(x['stock'] for x in F if x['stock'] > 0),
                   value_cost_mru=round(sum(x['stock'] * (x['cost_mru'] or 0) for x in F if x['stock'] > 0)),
                   sold_lines=sum(1 for x in store if x['u60'] > 0), sold_lines_at_zero=sum(1 for x in store if x['u60'] > 0 and x['stock'] <= 0),
                   top100_out_now=sum(1 for x in top if x['stock'] <= 0),
                   top100_out_before_arrival=sum(1 for x in top if h_arrive and out_before(x, h_arrive)),
                   top100_out_before_next=sum(1 for x in top if h_next and out_before(x, h_next)),
                   top100_shelf_gaps=sum(1 for x in top if x.get('shelf_gap'))),
        priority=dict(collections.Counter(x['priority'] for x in store if x['u60'] > 0 or x['uall'] > 0)),
        urgent=[_w(x) for x in top if x['priority'] in ('URGENT', 'HIGH')][:TOP],
        unfunded_urgent=[_w(x) for x in store if x['priority'] in ('URGENT', 'HIGH') and not x['fund_qty'] and (x['u60'] >= 5 or 'rank60' in x)][:TOP],
        flagship=flag,
        dead_stock=dict(lines=len(dead), units=sum(x['stock'] for x in dead), value_cost_mru=round(sum(x['stock'] * (x['cost_mru'] or 0) for x in dead))),
        overstock=dict(lines=len(over), value_cost_mru=round(sum(x['stock'] * (x['cost_mru'] or 0) for x in over))),
        integrity=dict(
            negative_stock=sum(1 for x in M if x['in_stock'] is not None and x['in_stock'] < 0),
            missing_cost_with_stock_or_sales=sum(1 for x in F if not x['cost_mru'] and (x['stock'] > 0 or x['u60'] > 0)),
            missing_price=sum(1 for x in M if not x['price_mru']),
            no_supplier_sold=sum(1 for x in F if not x['supplier'] and x['u60'] > 0),
            price_mismatch=sum(1 for x in M if x['woo_id'] != '' and x['price_mru'] is not None and float(x['price_mru']) != x['woo_price']),
            negative_landed_margin=sum(1 for x in F if x['margin'] is not None and x['margin'] < 0 and (x['stock'] > 0 or x['u60'] > 0)),
            not_on_website=sum(1 for x in M if x['woo_id'] == ''),
            generic_article_units=sum(x['u60'] for x in article), generic_article_revenue_mru=round(sum(x['r60'] for x in article))),
        website=dict(products=len(P), in_stock=sum(1 for p in P if p['is_in_stock']),
                     availability_pct=round(100 * sum(1 for p in P if p['is_in_stock']) / len(P), 1) if P else None),
        expiry=expiry_stats, delta=delta_data, open_questions=questions or [],
    )
    return res


def numbers_in(obj, acc=None):
    """All numbers in facts, as strings in the forms a writer would use (1234, 1,234, 1234.5, 12.3%)."""
    acc = set() if acc is None else acc
    if isinstance(obj, bool) or obj is None:
        return acc
    if isinstance(obj, (int, float)):
        v = float(obj)
        for s in (f'{v:.0f}', f'{v:,.0f}', f'{v:.2f}', f'{v:,.2f}', f'{v:.1f}', f'{v:,.1f}', f'{v * 100:.0f}'):
            acc.add(s)
        return acc
    if isinstance(obj, str):
        import re
        for m in re.finditer(r'\d[\d,]*(?:\.\d+)?', obj):
            acc.add(m.group(0))
            acc.add(m.group(0).replace(',', ''))
        return acc
    items = obj.values() if isinstance(obj, dict) else obj
    for v in items:
        numbers_in(v, acc)
    return acc


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['run', *sys.argv[1:], '--only', 'facts']))
