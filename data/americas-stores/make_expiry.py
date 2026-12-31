#!/usr/bin/env python3
"""Expiry check: in-stock lines whose Loyverse expiry tag is the run month or earlier, plus lines expiring soon.

Standing owner rule (7 September 2026): expiry tags are read on every run. Owner verdicts are keyed on
(SKU, tag) in owner-inputs.json `expiry_overrides`, so a verdict lapses when the tag changes.

Usage: python3 storectl.py run --date YYYY-MM-DD --only expiry
"""
from __future__ import annotations

import calendar
import sys

from storelib import fmt_day, parse_expiry_tag, read_json

SOON_MONTHS = 3


def _add_months(ym, n):
    y, m = ym
    m += n
    while m > 12:
        y, m = y + 1, m - 12
    return (y, m)


def expiry(run, F=None):
    """Return (markdown, stats)."""
    F = F if F is not None else read_json(run.model_path('forecast.json'))
    cutoff = run.derived['expiry_cutoff']
    soon_to = _add_months(cutoff, SOON_MONTHS)
    verdicts = {(o['sku'], o['tag']): o for o in run.inputs.get('expiry_overrides') or []}
    due, soon = [], []
    for x in F:
        ym = parse_expiry_tag(x.get('expiry_tag'))
        if not ym or x['stock'] <= 0:
            continue
        v = verdicts.get((x['sku'], x['expiry_tag']))
        row = (ym, x, v)
        if ym <= cutoff:
            due.append(row)
        elif ym <= soon_to:
            soon.append(row)
    key = lambda r: (r[0], -(r[1]['stock'] * (r[1]['cost_mru'] or 0)))
    due.sort(key=key)
    soon.sort(key=key)
    units = sum(x['stock'] for _, x, _ in due)
    cost = sum(x['stock'] * (x['cost_mru'] or 0) for _, x, _ in due)
    retail = sum(x['stock'] * (x['price_mru'] or 0) for _, x, _ in due)
    not_real = [(ym, x, v) for ym, x, v in due if v and v.get('verdict') == 'not_real']
    month = f'{calendar.month_name[cutoff[1]]} {cutoff[0]}'
    short = fmt_day(run.date, 'short')
    L = [f"# America's Stores — stock carrying an expiry tag of {month} or earlier ({fmt_day(run.date)})", '',
         "Loyverse categories hold expiry months. This is every item with positive stock whose tag is "
         f"{cutoff[0]}/{cutoff[1]:02d} or earlier, oldest first. **Standing instruction from the owner (7 September 2026): "
         "expiry tags must be read and applied in every purchasing session.** Verify each line on the shelf: if the tag is the "
         "true expiry date the stock is unsaleable and the reorder quantity rises; if a newer lot was received, correct the tag in Loyverse.", '']
    if not_real:
        names = '; '.join(f"{v.get('label') or x['name'][:40]} {x['sku']} ({x['expiry_tag']}, confirmed {fmt_day(v['confirmed_on'])})" for _, x, v in not_real)
        L += [f'Owner confirmed these tags are not real expiry dates, so that stock is counted as saleable: {names}. '
              'The verdict lapses automatically if the tag changes.', '']
    L += [f'{len(due)} lines, {units:,} units, {cost:,.0f} MRU at cost, {retail:,.0f} MRU at retail'
          + (f' ({len(not_real)} of them confirmed not real by the owner).' if not_real else '.'), '']

    def table(rows):
        out = [f'| Expiry tag | SKU | Product | Stock | Sold 60 d | Cost MRU | Value at cost MRU | Supplier | Owner verdict | In the {short} purchase |',
               '|---|---|---|---|---|---|---|---|---|---|']
        for (y, m), x, v in rows:
            verdict = 'tag not real' if v and v.get('verdict') == 'not_real' else (v.get('verdict', '') if v else '')
            out.append(f"| {y}/{m:02d} | {x['sku']} | {x['name'][:60].replace('|', '/')} | {x['stock']} | {x['u60']} | "
                       f"{x['cost_mru'] or '—'} | {x['stock'] * (x['cost_mru'] or 0):,.0f} | {x['supplier'] or '—'} | {verdict} | "
                       f"{('Buy ' + str(x['fund_qty'])) if x['fund_qty'] else ''} |")
        return out
    L += table(due)
    if soon:
        L += ['', f'## Expiring in the next {SOON_MONTHS} months', '',
              f'{len(soon)} more lines carry a tag up to {soon_to[0]}/{soon_to[1]:02d}: sell these first and do not reorder them in bulk.', '']
        L += table(soon)
    stats = dict(lines=len(due), units=units, cost_mru=round(cost), retail_mru=round(retail), not_real=len(not_real),
                 soon_lines=len(soon), cutoff=f'{cutoff[0]}/{cutoff[1]:02d}',
                 funded_with_due_tag=[x['sku'] for _, x, v in due if x['fund_qty'] and not (v and v.get('verdict') == 'not_real')])
    return '\n'.join(L) + '\n', stats


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['run', *sys.argv[1:], '--only', 'expiry']))
