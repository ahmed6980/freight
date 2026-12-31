#!/usr/bin/env python3
"""Demand forecast, need and budget allocation for one run.

Inputs: master.json for the run, the run's owner-inputs.json (budget, vessel dates, incoming lots,
priority list, screenshot sets, standing overrides). Outputs: forecast.json / forecast.csv /
envelope.json / forecast_summary.json in the run's model folder.

Usage: python3 storectl.py run --date YYYY-MM-DD --only forecast
"""
from __future__ import annotations

import collections
import csv
import datetime as dt
import math
import sys

from storelib import StoreError, first_empty_day, fmt_day, parse_date, read_json, shelf_gaps, write_csv, write_json

CSV_KEYS = ['rank60', 'sku', 'name', 'supplier', 'woo_parent', 'woo_sub', 'stock', 'incoming', 'u60', 'uall', 'rate_basis', 'weekly',
            'days_cover', 'need', 'priority', 'cost_mru_used', 'cost_usd', 'landed_usd', 'sell_price', 'gross_margin', 'margin', 'fund_qty',
            'fund_usd', 'note', 'expiry_tag', 'last_sale']
ORDER = {'URGENT': 0, 'HIGH': 1, 'MEDIUM': 2, 'OK': 3, 'NONE': 4}


def load_incoming(run):
    """In-transit lots -> ({sku: units}, {sku: hold note}, [lot summaries], {sku: [(eta_day, units)]}).

    Each lot names a pipe-delimited file (sku|...|units|...), optional aliases (lot key -> Loyverse SKU),
    unit overrides (sku -> units, replaces the file's figure) and unmatched keys whose units are held
    against a list of SKUs instead of netted (e.g. AriZona cases of unknown flavour).
    """
    inc = collections.defaultdict(int)
    by_sku = collections.defaultdict(list)
    holds, lots = {}, []
    for lot in run.inputs.get('incoming') or []:
        li = collections.defaultdict(int)
        with open(run.path(lot['file']), encoding='utf-8', newline='') as f:
            for x in csv.DictReader(f, delimiter='|'):
                li[x['sku']] += int(x['units'])
        for a, t in (lot.get('aliases') or {}).items():
            li[t] += li.pop(a, 0)
        for s, units in (lot.get('unit_overrides') or {}).items():
            li[s] = units
        for um in lot.get('unmatched') or []:
            units = li.pop(um['key'], 0)
            note = um['note'].format(units=units)
            for s in um['hold_skus']:
                holds[s] = note
        eta = lot.get('eta')
        # a lot with no ETA cannot be relied on before this purchase lands
        eta_day = (parse_date(eta) - run.date).days if eta else run.derived.get('h_arrive', 0)
        for s, units in li.items():
            inc[s] += units
            if units:
                by_sku[s].append((max(eta_day, 0), units))
        lots.append(dict(lot=lot.get('lot', ''), eta=lot.get('eta'), skus=sum(1 for u in li.values() if u), units=sum(li.values())))
    return inc, holds, lots, by_sku


def est(S, spec):
    """Cost a priority-list or screenshot line: Loyverse cost unless the owner gave an estimate."""
    sku = spec.get('sku')
    x = S.get(sku)
    c = spec['usd_each'] if spec.get('usd_each') is not None else (x['cost_usd'] if x else None)
    qty = spec['qty']
    return dict(sku=sku or '(new)', name=x['name'] if x else '', stock=x['stock'] if x else None, u60=x['u60'] if x else None,
                uall=x['uall'] if x else None, qty=qty, usd_each=c, usd=round(qty * c, 2) if c else 0.0,
                cost_source=spec.get('cost_source', 'Loyverse cost'), note=spec.get('note', ''))


def _picture_row(item):
    row = [item['num'], item['label'], item['sku']]
    if 'match' in item:
        row.append(item['match'])
    row.append(item['rec'])
    return row


def forecast(run, master=None):
    """Return (rows, envelope, summary). Mutates nothing on disk; see write()."""
    d = run.derived
    for k in ('h_arrive', 'h_next', 'h_cover'):
        if k not in d:
            raise StoreError('owner inputs are incomplete: this_purchase.eta, next_purchase.eta and safety_days are needed (run "storectl.py validate")', 5)
    R = master if master is not None else read_json(run.model_path('master.json'))
    m, inp = run.model, run.inputs
    FX = float(run.inp('fx_mru_per_usd'))
    LANDED = float(run.inp('landed_factor'))
    BUDGET = float(run.inp('budget_usd'))
    H_ARRIVE, H_NEXT, H_COVER = d['h_arrive'], d['h_next'], d['h_cover']
    FULL_DAYS, F0 = d['full_days'], d['f0']
    MIN_UNITS = int(run.inp('min_units_over_horizon', 6))
    MIN_RATE = d['min_rate']
    WINDOW = d['window_days']
    RATE_CAP = float(m.get('rate_cap', 1.5))
    MIN_PRE = int(m.get('min_pre_window_days', 30))
    PRE_LABEL = d['pre_window_label']
    fund = inp.get('funding') or {}
    SLICE, THIN_SLICE = int(fund.get('slice_days', 28)), int(fund.get('thin_slice_days', 14))
    THIN = float(fund.get('thin_margin', 0.15))
    TIERS = int(fund.get('tiers', 8))
    CASES = fund.get('case_multiple') or {}

    inc, HOLD, _lots, LOTS = load_incoming(run)
    GAP_AWARE = m.get('cover_rule', 'legacy_combined') == 'gap_aware'
    EXCLUDE = set(inp.get('exclude') or [])
    WHOLESALE = set(inp.get('wholesale') or [])
    COST_OVERRIDE = {}
    for sku, o in (inp.get('cost_override') or {}).items():
        COST_OVERRIDE[sku] = o

    rows = []
    for r in R:
        if r['sku'] in EXCLUDE:
            continue
        stock = r['in_stock'] or 0
        u60, uall = r['u60'], r['uall']
        rate_raw = u60 / WINDOW
        if stock <= 0 and u60 > 0:
            rate = min(u60 / r['active_days'], rate_raw * RATE_CAP)
            basis = f"{u60} in {r['active_days']} active days (sold out {r['last_sale'][5:]})"
        elif stock <= 0 and uall > 0 and r['last_sale']:
            first = max(dt.date.fromisoformat(r['first_sale']), F0)
            last = dt.date.fromisoformat(r['last_sale'])
            act = max((last - first).days + 1, MIN_PRE)
            rate = min(uall / act, (uall / FULL_DAYS) * RATE_CAP)
            basis = f"{uall} {PRE_LABEL}, sold out {r['last_sale'][5:]}"
        else:
            rate = rate_raw
            basis = f"{u60} in {WINDOW} days"
        incoming = inc.get(r['sku'], 0)
        cover = stock + incoming
        need = max(math.ceil(rate * H_COVER - cover), 0) if rate > 0 else 0
        days_cover = round(cover / rate) if rate > 0 else (9999 if cover > 0 else 0)
        extra = {}
        if GAP_AWARE:
            # stock in transit counts only from its ETA: a line can be empty before its lot lands (a shelf gap)
            lots = LOTS.get(r['sku'], [])
            fe = first_empty_day(stock, rate, lots, H_COVER)
            gaps = shelf_gaps(stock, rate, lots, H_COVER)
            if rate == 0:
                pr = 'NONE'
            elif fe is not None and fe < H_ARRIVE:
                pr = 'URGENT'
            elif fe is not None and fe < H_NEXT:
                pr = 'HIGH'
            elif need > 0:
                pr = 'MEDIUM'
            else:
                pr = 'OK'
            D0 = run.date
            gap_txt = ''
            if gaps:
                a, b = gaps[0]
                gap_txt = f"empty {fmt_day(D0 + dt.timedelta(days=int(a)), 'short')} to {fmt_day(D0 + dt.timedelta(days=int(b)), 'short')}"
            extra = dict(lots=[[e, q] for e, q in lots], days_cover_on_hand=round(stock / rate) if rate > 0 else (9999 if stock > 0 else 0),
                         first_empty_day=round(fe, 1) if fe is not None else None, shelf_gap=gap_txt)
        elif rate == 0:
            pr = 'NONE'
        elif cover < rate * H_ARRIVE:
            pr = 'URGENT'
        elif cover < rate * H_NEXT:
            pr = 'HIGH'
        elif need > 0:
            pr = 'MEDIUM'
        else:
            pr = 'OK'
        o = COST_OVERRIDE.get(r['sku'])
        if o is not None and (o.get('when_loyverse_cost') is None or o['when_loyverse_cost'] == r['cost_mru']):
            cost_mru = o['mru']
        else:
            cost_mru = r['cost_mru']
        cost_usd = round(cost_mru / FX, 2) if cost_mru else None
        price = r['woo_price'] if r['woo_price'] != '' else r['price_mru']     # website price is what the customer sees
        margin = (price - cost_mru * LANDED) / price if price and cost_mru else None   # landed margin
        gross = (price - cost_mru) / price if price and cost_mru else None
        rows.append(dict(r, stock=stock, rate=round(rate, 4), rate_basis=basis, weekly=round(rate * 7, 1), incoming=incoming, need=need,
                         days_cover=days_cover, priority=pr, cost_mru_used=cost_mru, cost_usd=cost_usd,
                         landed_usd=round(cost_usd * LANDED, 2) if cost_usd else None, sell_price=price,
                         margin=round(margin, 3) if margin is not None else None,
                         gross_margin=round(gross, 3) if gross is not None else None,
                         wholesale=r['sku'] in WHOLESALE, fund_qty=0, fund_usd=0.0, note='', **extra))

    store = [x for x in rows if not x['wholesale']]
    top100 = sorted(store, key=lambda x: (-x['u60'], -x['r60']))[:int(m.get('top_n', 100))]
    for n, x in enumerate(top100, 1):
        x['rank60'] = n

    # ---- envelope: the owner priority list and screenshot products, funded before replenishment ----
    S = {x['sku']: x for x in rows}
    prio = [dict(label=it['label'], **est(S, it)) for it in (inp.get('priority_list') or {}).get('items', [])]
    envelope = dict(priority=prio)
    sets = inp.get('screenshot_sets') or []
    extras = []
    for i, ss in enumerate(sets):
        envelope['pictures' if i == 0 else f"pictures_{ss['id'].lower()}"] = [_picture_row(it) for it in ss.get('items', [])]
    per_set = []
    for ss in sets:
        e = [est(S, spec) for spec in ss.get('extra', [])]
        per_set.append((ss['id'], e))
        extras += e
    envelope['picture_extra'] = extras
    for sid, e in per_set:
        envelope[f'picture_extra_{sid.lower()}'] = e
    env_priority = round(sum(e['usd'] for e in prio), 2)
    env_pictures = round(sum(e['usd'] for e in extras), 2)
    NEW_ENV = env_priority + env_pictures
    envelope.update(env_priority=env_priority, env_pictures=env_pictures, env_total=NEW_ENV)

    # ---- budget allocation across existing lines ----
    for x in store:
        notes = []
        if x['need'] > 0 and not x['cost_usd']:
            notes.append('no cost in Loyverse: cannot budget')
        if x['sku'] in HOLD:
            notes.append(HOLD[x['sku']])
        if x['margin'] is not None and x['margin'] < 0:
            notes.append(f'landed cost {x["cost_mru_used"]*LANDED:.0f} > price {x["sell_price"]:.0f} MRU: fix cost/price before reorder')
        elif x['margin'] is not None and x['margin'] < THIN:
            notes.append(f'landed margin {x["margin"]*100:.0f}%: reprice')
        if x['need'] > 0 and x['cost_usd'] and x['rate'] < MIN_RATE and 'rank60' not in x:
            notes.append(f'slow line (<{MIN_UNITS} units per {H_COVER} d): not funded')
        x['note'] = '; '.join(notes)
    cand = [x for x in store if x['need'] > 0 and x['cost_usd'] and x['sku'] not in HOLD
            and (x['margin'] is None or x['margin'] >= 0) and (x['rate'] >= MIN_RATE or 'rank60' in x)]
    # flagship: the number-one unit seller is funded first with one thin slice while its price stays below the floor
    FLAGSHIP = {}
    for sku, f in (inp.get('flagship') or {}).items():
        x = S.get(sku)
        if x and (f.get('while_price_below') is None or (x['sell_price'] or 0) < f['while_price_below']):
            FLAGSHIP[sku] = f
    cand.sort(key=lambda x: (0 if x['sku'] in FLAGSHIP else 1, ORDER[x['priority']], -x['r60']))
    for x in cand:
        if x['sku'] in FLAGSHIP:
            x['note'] = FLAGSHIP[x['sku']]['note']
    budget = round(BUDGET - NEW_ENV, 2)
    spent = 0.0
    for x in cand:
        x['remaining'] = x['need']
    for tier in range(TIERS):
        for x in cand:
            if x['remaining'] <= 0:
                continue
            thin = x['margin'] is not None and x['margin'] < THIN
            if thin and tier > 0:
                continue                                   # thin-margin lines: one short slice, then reprice
            sl = min(x['remaining'], max(math.ceil(x['rate'] * (THIN_SLICE if thin else SLICE)), 1))
            case = CASES.get(x['supplier'])
            if case:
                sl = min(max(case, int(math.ceil(sl / case) * case)), max(x['remaining'], case))
            c = sl * x['cost_usd']
            if spent + c > budget:
                continue
            x['fund_qty'] += sl
            x['fund_usd'] = round(x['fund_qty'] * x['cost_usd'], 2)
            x['remaining'] -= sl
            spent += c
    summary = dict(h_arrive=H_ARRIVE, h_next=H_NEXT, h_cover=H_COVER, landed=LANDED, budget=BUDGET, envelope=NEW_ENV,
                   env_priority=env_priority, env_pictures=env_pictures, existing_budget=budget, existing_spent=round(spent, 2),
                   lines=sum(1 for x in cand if x['fund_qty']), units=sum(x['fund_qty'] for x in cand),
                   total=round(spent + NEW_ENV, 2), unallocated=round(BUDGET - spent - NEW_ENV, 2))
    return rows, envelope, summary


def write(run, rows, envelope, summary):
    write_json(run.model_path('envelope.json'), envelope)
    write_json(run.model_path('forecast.json'), rows)
    write_json(run.model_path('forecast_summary.json'), summary, ensure_ascii=True)
    ordered = sorted(rows, key=lambda x: (x.get('rank60', 999), -x['u60']))
    write_csv(run.model_path('forecast.csv'), ordered, CSV_KEYS, extrasaction='ignore', rowfn=lambda x: {k: x.get(k, '') for k in CSV_KEYS})


def describe(rows, summary):
    """Short console summary (what the old script printed)."""
    store = [x for x in rows if not x['wholesale']]
    sup = collections.defaultdict(lambda: [0, 0, 0.0])
    for x in store:
        if x['fund_qty']:
            s = sup[x['supplier'] or 'Unassigned']
            s[0] += 1
            s[1] += x['fund_qty']
            s[2] += x['fund_usd']
    lines = [f"budget {summary['budget']:.2f} USD: envelope {summary['envelope']:.2f}, existing lines {summary['existing_spent']:.2f} "
             f"on {summary['lines']} lines ({summary['units']} units), unallocated {summary['unallocated']:.2f}",
             'priority (lines with any sales) ' + str(dict(collections.Counter(x['priority'] for x in store if x['u60'] > 0 or x['uall'] > 0)))]
    for k, v in sorted(sup.items(), key=lambda kv: -kv[1][2]):
        lines.append(f'  {k:14} {v[0]:>3} lines {v[1]:>5} units {v[2]:>8.2f} USD')
    return '\n'.join(lines)


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['run', *sys.argv[1:], '--only', 'forecast']))
