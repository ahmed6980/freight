#!/usr/bin/env python3
"""Purchasing report v2 (19 sections) for runs after 7 September 2026.

Every figure is computed from the run's model files. Judgement lives in narrative slots, Markdown files that
Claude writes for each run from facts.json: runs/<D>/narrative/<slot>.md. A missing slot renders a placeholder
and keeps the report PROVISIONAL. render() also returns lint warnings for the narrative.

Usage: python3 storectl.py run --date YYYY-MM-DD --only report
"""
from __future__ import annotations

import collections
import datetime as dt
import re
import sys

import storelib as L

SLOTS = [  # (slot, section it belongs to, what to write)
    ('decision_summary', 1, 'the five decisions that matter most for this purchase, with the figures from facts.json'),
    ('integrity_notes', 3, 'what the integrity counts mean for this purchase and which ones to fix first'),
    ('review_before_reorder', 16, 'lines to reprice, correct or stop before they are bought again, and why'),
    ('category_strategy', 17, 'which categories to expand, keep, reduce or restructure, from the category tables'),
    ('website', 18, 'what to change on americasstores.com, from the website figures and the delta'),
    ('checklist', 19, 'owner actions before and after the purchase, in order'),
]
n = lambda v: f'{v:,.0f}'
u = lambda v: f'{v:,.2f}'


def esc(s):
    return str(s).replace('|', '/').replace('\n', ' ')


def tbl(head, rows):
    o = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    o += ['| ' + ' | '.join(esc(c) for c in r) + ' |' for r in rows]
    return '\n'.join(o)


def short(text, limit=45):
    """Cut at a word boundary and drop an unclosed bracket, so names do not end mid-word."""
    text = ' '.join(str(text).split())
    if len(text) > limit:
        text = text[:limit].rsplit(' ', 1)[0]
    if text.count('(') > text.count(')'):
        text = text[:text.rfind('(')].rstrip()
    return text.rstrip(' ,;:-')


def pct(a, b):
    return f'{100 * a / b:.0f}%' if b else '—'


def proj(x, day):
    """Units on the shelf `day` days after the run date, without any new purchase."""
    if 'lots' in x and hasattr(L, 'project'):
        return L.project(x['stock'], x['rate'], x['lots'], day)
    return max(x['stock'] + x['incoming'] - x['rate'] * day, 0)


def narrative_dir(run):
    """runs/<D>/narrative/, or <out>/narrative/ when the run writes to an --out folder that has one."""
    if run.out and (run.out / 'narrative').is_dir():
        return run.out / 'narrative'
    return run.dir / 'narrative'


def narrative(run):
    out = {}
    folder = narrative_dir(run)
    for slot, _, _ in SLOTS:
        p = folder / f'{slot}.md'
        out[slot] = p.read_text(encoding='utf-8').strip() if p.is_file() else None
    return out


def status(run, slots, questions):
    reasons = []
    d = run.date.isoformat()
    lv = run.src('loyverse', 'items').parent / 'manifest.json'
    pulled = (L.read_json(lv).get('pulled_utc') or '')[:10] if lv.is_file() else run.cfg.get('pulled_on')
    if run.cfg.get('kind') != 'full':
        reasons.append('website-only run: Loyverse was not refreshed')
    elif pulled != d:
        reasons.append(f'Loyverse data were pulled on {pulled or "an unknown date"}, not on the run date')
    if questions:
        reasons.append(f'{len(questions)} owner question(s) are open: ' + '; '.join(q['key'] for q in questions))
    missing = [s for s, _, _ in SLOTS if not slots.get(s)]
    if missing:
        reasons.append('narrative not yet written for: ' + ', '.join(missing))
    return ('FINAL' if not reasons else 'PROVISIONAL'), reasons, pulled


def lint(run, slots, computed_text, facts):
    import make_facts
    known = make_facts.numbers_in(facts)
    for m in re.finditer(r'\d[\d,]*(?:\.\d+)?', computed_text):
        known.add(m.group(0))
        known.add(m.group(0).replace(',', ''))
    warnings = []
    prev = L.previous_run(run.date, 'full')
    prev_slots = narrative(L.load_run(prev, need_receipts=False)) if prev else {}
    months = {name: i for i, name in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
                                                'September', 'October', 'November', 'December'], 1)}
    for slot, text in slots.items():
        if not text:
            continue
        for m in re.finditer(r'(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])', text):
            raw = m.group(0).rstrip('.,')
            digits = raw.replace(',', '').split('.')[0]
            sku_like = ',' not in raw and '.' not in raw and re.fullmatch(r'\d{5,6}', digits)
            if len(digits) >= 3 and raw not in known and raw.replace(',', '') not in known and not re.fullmatch(r'20\d\d', digits) \
                    and not sku_like:   # years and SKU numbers are fine
                warnings.append(f'{slot}: "{raw}" is not a figure in facts.json or the computed tables; check it')
        if prev_slots.get(slot) and prev_slots[slot] == text:
            warnings.append(f'{slot}: identical to the {prev} narrative; rewrite it for this run')
        for m in re.finditer(r'\b(\d{1,2}) (' + '|'.join(months) + r') (20\d\d)\b', text):
            when = dt.date(int(m.group(3)), months[m.group(2)], int(m.group(1)))
            if prev and when < L.parse_date(prev):
                warnings.append(f'{slot}: mentions {m.group(0)}, before the previous run ({prev}); is it still current?')
    return warnings


def render(run):
    """Return (markdown, lint warnings)."""
    import make_expiry
    import make_facts
    import make_order_pdfs
    import storectl
    d = run.derived
    F = L.read_json(run.model_path('forecast.json'))
    E = L.read_json(run.model_path('envelope.json'))
    SM = L.read_json(run.model_path('forecast_summary.json'))
    M = L.read_json(run.model_path('master.json'))
    fp = run.model_path('facts.json')
    questions = storectl.validate(run)
    if fp.is_file():
        facts = L.read_json(fp)
    else:
        dp = run.model_path('delta.json')
        facts = make_facts.facts(run, F, E, SM, M, make_expiry.expiry(run, F)[1], L.read_json(dp) if dp.is_file() else None, questions)
    slots = narrative(run)
    state, reasons, pulled = status(run, slots, questions)
    fx = float(run.inp('fx_mru_per_usd'))
    landed = float(run.inp('landed_factor'))
    store = [x for x in F if not x['wholesale']]
    top = sorted([x for x in F if 'rank60' in x], key=lambda x: x['rank60'])
    funded = sorted([x for x in F if x['fund_qty']], key=lambda x: -x['fund_usd'])
    lists = make_order_pdfs.supplier_lists(run, F, E)
    eta, nxt = d.get('this_eta'), d.get('next_eta')
    h_arrive, h_next, h_cover = d['h_arrive'], d['h_next'], d['h_cover']
    cover_end = run.date + dt.timedelta(days=h_cover)
    vessel = (run.inputs.get('this_purchase') or {}).get('vessel') or 'the next sailing'
    fs, fm = facts['stock'], facts['money']
    web_pulled = (facts['run'].get('website_pulled') or run.cfg.get('pulled_on') or '')[:10] or 'an unknown date'
    out, comp = [], []          # comp collects computed text (for the lint), out the whole report

    def w(s='', computed=True):
        out.append(s)
        if computed:
            comp.append(s)

    def slot(name):
        text = slots.get(name)
        w(text if text else f'> Narrative not written for this run (slot `{name}`): ' + dict((s, t) for s, _, t in SLOTS)[name] + '.', computed=False)
        w('')

    # ---------------------------------------------------------------- header
    w(f"# America's Stores — Purchasing Report, {L.fmt_day(run.date)}")
    w('')
    w(f'**Status: {state}.**' + ('' if state == 'FINAL' else ' ' + ' '.join(f'({i}) {r}.' for i, r in enumerate(reasons, 1))))
    w('')
    w(f"Built from Loyverse data pulled on {L.fmt_day(pulled) if pulled else 'an unknown date'} (last receipt {facts['run'].get('last_receipt') or 'unknown'}) "
      f"and the website catalogue pulled on {web_pulled}. Nothing in Loyverse or WooCommerce was changed; "
      f"every call was a read. Money is in MRU as recorded in Loyverse and in USD at {fx:g} MRU per USD. Margins are landed margins: cost "
      f"× {landed:g} for freight and duty, against the website price.")
    w('')

    # 1
    w('## 1. Decision summary')
    w('')
    w(f"This purchase loads on {vessel} and lands in Nouakchott about {L.fmt_day(eta)} ({h_arrive} days from the run date). "
      f"The recommendation is {u(fm['existing_spent'])} USD on {fm['lines']} existing lines ({n(fm['units'])} units) and {u(fm['envelope'])} USD on the "
      f"owner's priority list and screenshot products ({u(fm['env_priority'])} and {u(fm['env_pictures'])} USD), {u(fm['total'])} USD of a "
      f"{u(fm['budget'])} USD budget. By supplier: " + '; '.join(f"{make_order_pdfs.NAMES.get(s['supplier'], s['supplier'])} {u(s['usd'])} USD" for s in fm['by_supplier']) + '.')
    w('')
    slot('decision_summary')

    # 2
    w('## 2. Sources, windows and assumptions')
    w('')
    conf = lambda key: (run.inputs.get(key) or {}).get('confirmed_on') if isinstance(run.inputs.get(key), dict) else None
    src = lambda key: f'owner, {conf(key)}' if conf(key) else 'assumption (not confirmed by the owner)'
    rows = [
        ['Loyverse', f"{facts['run']['loyverse_items']} items; {facts['run']['receipts']} receipts from {d['history_start']} to {run.date}", f"pulled {pulled or '—'}"],
        ['Website (Store API)', f"{facts['website']['products']} products, {facts['website']['in_stock']} in stock", f"pulled {web_pulled}"],
        ['Sales window', f"{L.fmt_day(d['window_start'])} to {L.fmt_day(run.date)} ({d['window_days']} days)", 'config'],
        ['This purchase lands', f"{L.fmt_day(eta)} on {vessel} ({h_arrive} days)", src('this_purchase')],
        ['Next purchase lands', f"{L.fmt_day(nxt)} ({h_next} days)", src('next_purchase')],
        ['Safety stock', f"{run.inp('safety_days')} days, so cover runs to {L.fmt_day(cover_end)} ({h_cover} days)", src('safety_days')],
        ['Budget', f"{u(float(run.inp('budget_usd')))} USD of goods; freight and duty paid separately", src('budget_usd')],
        ['Landed cost', f"goods × {landed:g}", src('landed_factor')],
        ['Exchange rate', f"{fx:g} MRU per USD", src('fx_mru_per_usd')],
        ['Urgency rule', 'URGENT = empty before this purchase lands; HIGH = before the next one; MEDIUM = before cover ends'
         + ('; stock in transit counts only from its ETA' if run.model.get('cover_rule') == 'gap_aware' else '; stock in transit counted as if on hand (legacy rule)'), 'config'],
        ['Excluded lines', ', '.join(run.inputs.get('exclude') or []) or 'none', 'standing'],
        ['Wholesale lines (outside the store budget)', ', '.join(run.inputs.get('wholesale') or []) or 'none', 'standing'],
    ]
    for sku, o in (run.inputs.get('cost_override') or {}).items():
        rows.append([f'Cost override {sku}', f"{o['mru']} MRU while Loyverse shows {o.get('when_loyverse_cost')}", o.get('reason', '')])
    for sku, f in (run.inputs.get('flagship') or {}).items():
        rows.append([f'Flagship {sku}', f['note'], f"applies while the price is below {f.get('while_price_below')} MRU"])
    w(tbl(['Input', 'Value', 'Source'], rows))
    w('')

    # 3
    w('## 3. Data integrity')
    w('')
    ig, ex = facts['integrity'], facts.get('expiry') or {}
    w(tbl(['Check', 'Count', 'Why it matters'], [
        ['Stock tagged with an expiry month at or before the run month', f"{ex.get('lines', '—')} lines, {n(ex.get('units', 0))} units, {n(ex.get('cost_mru', 0))} MRU at cost",
         f"see the expiry list; {ex.get('not_real', 0)} confirmed not real by the owner"],
        ['Funded lines whose stock carries a due expiry tag', len(ex.get('funded_with_due_tag') or []), 'check the shelf before buying more: ' + ', '.join(ex.get('funded_with_due_tag') or []) or '—'],
        ['Negative stock', ig['negative_stock'], 'sales rung before receipt'],
        ['No cost, with stock or sales', ig['missing_cost_with_stock_or_sales'], 'margin unknown; cannot be budgeted'],
        ['No retail price', ig['missing_price'], 'sold at whatever the cashier types'],
        ['Sold in the window but no supplier', ig['no_supplier_sold'], 'shopping lists cannot place them'],
        ['Register price differs from the website', ig['price_mismatch'], 'customers see one price and pay another'],
        ['Landed cost above the selling price (with stock or sales)', ig['negative_landed_margin'], 'sold at a loss; excluded from funding'],
        ['Loyverse items not on the website', ig['not_on_website'], 'invisible online'],
        ['Generic "Article" register line', f"{ig['generic_article_units']} units, {n(ig['generic_article_revenue_mru'])} MRU in the window", 'sales that decrement no product'],
    ]))
    w('')
    slot('integrity_notes')

    # 4
    w('## 4. Current inventory')
    w('')
    w(f"{fs['lines_in_stock']} items have stock: {n(fs['units'])} units, {n(fs['value_cost_mru'])} MRU at cost ({u(fs['value_cost_mru'] / fx)} USD). "
      f"Of the {fs['sold_lines']} store lines that sold in the window, {fs['sold_lines_at_zero']} are at zero today. Of the Top 100, {fs['top100_out_now']} are out "
      f"today, {fs['top100_out_before_arrival']} will be empty before this purchase lands and {fs['top100_out_before_next']} before the next one.")
    w('')
    outs = sorted([x for x in store if x['u60'] > 0 and x['stock'] <= 0], key=lambda x: -x['u60'])[:25]
    if outs:
        w(tbl(['SKU', 'Product', 'Sold in window', 'Per week', 'Last sale', 'Incoming'], [[x['sku'], x['name'][:55], x['u60'], x['weekly'], x['last_sale'], x['incoming'] or ''] for x in outs]))
        w('')

    # 5
    w('## 5. Incoming inventory')
    w('')
    lots = run.inputs.get('incoming') or []
    if lots:
        import forecast as fc
        _, holds, lot_rows, _lots = fc.load_incoming(run)
        w(tbl(['Lot', 'ETA', 'SKUs', 'Units'], [[x['lot'], x['eta'] or '—', x['skus'], n(x['units'])] for x in lot_rows]))
        w('')
        inc = sorted([x for x in F if x['incoming']], key=lambda x: -x['incoming'])
        w(tbl(['SKU', 'Product', 'Incoming', 'On hand', 'Per week', 'Days on hand', 'Days incl. incoming', 'Priority'],
              [[x['sku'], x['name'][:50], x['incoming'], x['stock'], x['weekly'], x.get('days_cover_on_hand', '—'), x['days_cover'] if x['days_cover'] < 9999 else '—', x['priority']] for x in inc]))
        if holds:
            w('')
            w('Held, not netted: ' + '; '.join(sorted(set(holds.values()))) + ' (SKUs ' + ', '.join(sorted(holds)) + ').')
    else:
        w('Nothing is recorded as in transit for this run.' + (' The owner confirmed this.' if run.inputs.get('incoming_confirmed_on') else ' The owner has not confirmed it (see the open questions).'))
    w('')

    # 6
    w('## 6. Projected inventory')
    w('')
    w(f"Top 100 without any new purchase. Units are rounded; zero means the shelf is empty on that date."
      + (' A shelf gap means the line runs out before its incoming lot arrives.' if any(x.get('shelf_gap') for x in top) else ''))
    w('')
    w(tbl(['#', 'SKU', 'Product', 'On hand', 'Incoming', 'Per week', f'At {L.fmt_day(eta, "short")} (arrival)', f'At {L.fmt_day(nxt, "short")}', f'At {L.fmt_day(cover_end, "short")}', 'Shelf gap', 'Priority'],
          [[x['rank60'], x['sku'], x['name'][:45], x['stock'], x['incoming'] or '', x['weekly'], n(proj(x, h_arrive)), n(proj(x, h_next)), n(proj(x, h_cover)),
            x.get('shelf_gap') or '', x['priority']] for x in top]))
    w('')

    # 7, 8
    cat = collections.defaultdict(lambda: dict(skus=0, instock=0, units=0, u60=0, r60=0.0, sold=0, so=0, need=0, fund=0.0))
    for x in F:
        for key in [(x['woo_parent'] or '(not on website)', ''), (x['woo_parent'] or '(not on website)', x['woo_sub'] or '(no subcategory)')]:
            a = cat[key]
            a['skus'] += 1
            a['u60'] += x['u60']
            a['r60'] += x['r60']
            a['fund'] += x['fund_usd']
            if x['stock'] > 0:
                a['instock'] += 1
                a['units'] += x['stock']
            if x['u60'] > 0:
                a['sold'] += 1
            if x['u60'] > 0 and x['stock'] <= 0:
                a['so'] += 1
            if x['need'] > 0 and not x['wholesale']:
                a['need'] += 1
    head = ['SKUs', 'In stock', 'Availability', 'Units on hand', 'SKUs sold', 'Units sold', 'Revenue MRU', 'Sold-out lines', 'Lines needing stock', 'Funded USD']
    vals = lambda a: [a['skus'], a['instock'], pct(a['instock'], a['skus']), n(a['units']), a['sold'], a['u60'], n(a['r60']), a['so'], a['need'], u(a['fund'])]
    w('## 7. Category availability')
    w('')
    w('Website parent categories; stock and sales from Loyverse; availability is the share of SKUs with positive stock.')
    w('')
    w(tbl(['Category'] + head, [[k[0]] + vals(a) for k, a in sorted(((k, a) for k, a in cat.items() if k[1] == ''), key=lambda kv: -kv[1]['r60'])]))
    w('')
    w('## 8. Subcategory availability')
    w('')
    w(tbl(['Category', 'Subcategory'] + head, [[k[0], k[1]] + vals(a) for k, a in sorted(((k, a) for k, a in cat.items() if k[1] != ''), key=lambda kv: (kv[0][0], -kv[1]['r60']))]))
    w('')

    # 9
    sa = facts['sales']
    w(f"## 9. Sales, {L.fmt_day(d['window_start'])} to {L.fmt_day(run.date)}")
    w('')
    w(f"{sa['receipts']} sale receipts, {n(sa['units'])} units, {n(sa['revenue_mru'])} MRU ({u(sa['revenue_usd'])} USD); average basket {n(sa['avg_basket_mru'] or 0)} MRU. "
      f"Recorded gross margin {sa['recorded_margin_pct']}%"
      + (f", about {sa['margin_excl_no_cost_pct']}% once lines with no recorded cost are left out" if sa.get('margin_excl_no_cost_pct') is not None else '') + ' (before freight and duty).')
    w('')
    w(tbl(['Month', 'Receipts', 'Units', 'Revenue MRU', 'Average basket MRU'], [[m['month'], m['receipts'], n(m['units']), n(m['revenue_mru']), n(m['revenue_mru'] / m['receipts']) if m['receipts'] else '—'] for m in sa['by_month']]))
    w('')
    rec = run.receipts()
    weeks = collections.defaultdict(lambda: [0, 0.0, 0])
    for r in rec:
        day = dt.date.fromisoformat(r['receipt_date'][:10])
        if r['receipt_type'] == 'SALE' and d['window_start'] <= day <= run.date:
            k = (day - d['window_start']).days // 7
            weeks[k][0] += 1
            weeks[k][1] += r['total_money']
            weeks[k][2] += sum(li['quantity'] for li in r['line_items'])
    w(tbl(['Week from', 'Receipts', 'Units', 'Revenue MRU'], [[(d['window_start'] + dt.timedelta(days=7 * k)).isoformat(), v[0], n(v[2]), n(v[1])] for k, v in sorted(weeks.items())]))
    w('')
    w(tbl(['SKU', 'Product', 'Units', 'Revenue MRU', 'Recorded margin', 'On hand', 'Days cover'],
          [[x['sku'], x['name'][:50], x['u60'], n(x['r60']), f"{100 * (x['r60'] - x['cogs60']) / x['r60']:.0f}%" if x['r60'] else '', x['stock'],
            x['days_cover'] if x['days_cover'] < 9999 else '—'] for x in sorted(F, key=lambda x: -x['r60'])[:25]]))
    w('')

    # 10
    pc = facts['priority']
    need_cost = sum(x['need'] * x['cost_usd'] for x in store if x['need'] > 0 and x['cost_usd'])
    w('## 10. Demand forecast')
    w('')
    w(f"Of the store lines with any sales since {d['history_start']}: {pc.get('URGENT', 0)} URGENT, {pc.get('HIGH', 0)} HIGH, {pc.get('MEDIUM', 0)} MEDIUM, "
      f"{pc.get('OK', 0)} covered to {L.fmt_day(cover_end)}. Buying every unit of every need would cost about {u(need_cost)} USD against {u(fm['budget'])} USD, so "
      f"funding goes in slices of {(run.inputs.get('funding') or {}).get('slice_days', 28)} days, in priority order.")
    w('')
    w(f"Demand is units sold in the window ÷ {d['window_days']} days. A line at zero stock is measured over the days it was on the shelf, capped at "
      f"{run.model.get('rate_cap', 1.5)}× the window rate; a line that sold out before the window is measured over its earlier selling days. "
      "Seasonality is not modelled.")
    w('')

    # 11
    w('## 11. Top 100 with recommended quantities')
    w('')
    w(f"Ranked by units sold in the window (store lines only). They sold {n(sum(x['u60'] for x in top))} of {n(sum(x['u60'] for x in store))} store units. "
      f"Need = demand to {L.fmt_day(cover_end)} less stock and incoming. {sum(1 for x in top if x['fund_qty'])} of the 100 are funded.")
    w('')
    w(tbl(['#', 'SKU', 'Product', 'Supplier', 'Subcategory', 'On hand', 'Incoming', 'Sold', 'Per wk', 'Days on hand', 'Days incl. incoming', 'Need', 'Priority',
           'Cost USD', 'Landed margin', 'Buy', 'USD', 'Note'],
          [[x['rank60'], x['sku'], x['name'][:48], x['supplier'] or '—', x['woo_sub'][:22], x['stock'], x['incoming'] or '', x['u60'], x['weekly'],
            x.get('days_cover_on_hand', '—'), x['days_cover'] if x['days_cover'] < 9999 else '—', x['need'] or '', x['priority'] + (' (gap)' if x.get('shelf_gap') else ''),
            u(x['cost_usd']) if x['cost_usd'] else '—', f"{x['margin'] * 100:.0f}%" if x['margin'] is not None else '—', x['fund_qty'] or '',
            u(x['fund_usd']) if x['fund_usd'] else '', x['note'][:60]] for x in top]))
    w('')
    extra = [x for x in funded if 'rank60' not in x]
    if extra:
        w('Funded lines outside the Top 100:')
        w('')
        w(tbl(['SKU', 'Product', 'Supplier', 'On hand', 'Sold', 'Per wk', 'Need', 'Priority', 'Cost USD', 'Buy', 'USD'],
              [[x['sku'], x['name'][:48], x['supplier'] or '—', x['stock'], x['u60'], x['weekly'], x['need'], x['priority'], u(x['cost_usd']), x['fund_qty'], u(x['fund_usd'])] for x in extra]))
        w('')

    # 12
    w('## 12. Budget allocation')
    w('')
    pr_n = sum(1 for e in E['priority'] if e['usd'])
    px_n = sum(1 for e in E['picture_extra'] if e['usd'])
    w(tbl(['Block', 'Lines', 'USD', 'Share'], [
        ['Existing lines (section 11)', fm['lines'], u(fm['existing_spent']), pct(fm['existing_spent'], fm['budget'])],
        ["Owner priority list (section 15)", pr_n, u(fm['env_priority']), pct(fm['env_priority'], fm['budget'])],
        ['Screenshot products (section 14)', px_n, u(fm['env_pictures']), pct(fm['env_pictures'], fm['budget'])],
        ['Unallocated', '', u(fm['unallocated']), pct(fm['unallocated'], fm['budget'])],
        ['Total', '', u(fm['total']), pct(fm['total'], fm['budget'])]]))
    w('')
    for title, keyf in (('By category', lambda x: x['woo_parent'] or '—'), ('By priority', lambda x: x['priority'])):
        agg = collections.defaultdict(lambda: [0, 0, 0.0])
        for x in funded:
            a = agg[keyf(x)]
            a[0] += 1
            a[1] += x['fund_qty']
            a[2] += x['fund_usd']
        w(f'{title} (existing lines):')
        w('')
        w(tbl(['Group', 'Lines', 'Units', 'USD'], [[k, v[0], n(v[1]), u(v[2])] for k, v in sorted(agg.items(), key=lambda kv: -kv[1][2])]))
        w('')

    # 13
    w('## 13. Supplier shopping lists')
    w('')
    w('Quantities are store units; convert to packs or cases at the shelf. Rows marked * carry an estimated cost to replace with the shelf price. '
      'Each list is also a PDF in ' + L.rel(run.pdf_path('x').parent) + '.')
    w('')
    for key, rows_ in lists:
        w(f"### {make_order_pdfs.NAMES.get(key, key)} — {len(rows_)} lines, {n(sum(r['qty'] for r in rows_))} units, {u(sum(r['line'] for r in rows_))} USD")
        w('')
        w(tbl(['SKU', 'Product', 'Buy', 'Unit cost USD', 'Line USD', 'Block', 'Note'],
              [[r['sku'], r['name'][:55], r['qty'], u(r['unit']) + (' *' if r['est'] else ''), u(r['line']), r['block'], (r['note'] or '')[:60]] for r in rows_]))
        w('')

    # 14
    w('## 14. Screenshot products')
    w('')
    sets = run.inputs.get('screenshot_sets') or []
    if not sets:
        w('No screenshots were supplied for this purchase.')
        w('')
    S = {x['sku']: x for x in F}
    for ss in sets:
        w(f"Set {ss['id']} (received {ss.get('received', '—')}): {ss.get('note', '')}")
        w('')
        w(tbl(['#', 'Product as shown', 'SKU', 'Match', 'On hand', 'Sold', 'Recommendation'],
              [[it['num'], it['label'], it['sku'] or 'none', it.get('match', 'matched' if it['sku'] else 'SCREENSHOT PRODUCT — MATCH NOT CONFIRMED'),
                (S.get(it['sku']) or {}).get('stock', '—'), (S.get(it['sku']) or {}).get('u60', '—'), it['rec']] for it in ss.get('items', [])]))
        w('')
    if E['picture_extra']:
        w(tbl(['SKU', 'Product', 'Buy', 'Unit USD', 'Line USD', 'Cost basis'],
              [[e['sku'], e['note'][:50], e['qty'], u(e['usd_each']) if e['usd_each'] else '—', u(e['usd']), e['cost_source']] for e in E['picture_extra']]))
        w('')

    # 15
    w('## 15. Owner priority list')
    w('')
    if E['priority']:
        w(f"Funded before replenishment: {u(fm['env_priority'])} USD on {pr_n} lines.")
        w('')
        w(tbl(['Item', 'SKU', 'On hand', 'Sold', 'Buy', 'Unit USD', 'Line USD', 'Cost basis', 'Note'],
              [[e['label'], e['sku'], e['stock'] if e['stock'] is not None else '—', e['u60'] if e['u60'] is not None else '—', e['qty'] or '—',
                u(e['usd_each']) if e['usd_each'] else '—', u(e['usd']) if e['usd'] else '—', e['cost_source'], e['note'][:80]] for e in E['priority']]))
    else:
        w('No priority list was given for this purchase.')
    w('')

    # 16
    dead = sorted([x for x in F if x['stock'] > 0 and x['uall'] == 0], key=lambda x: -(x['stock'] * (x['cost_mru'] or 0)))
    over = sorted([x for x in F if x['stock'] > 0 and x['rate'] > 0 and x['days_cover'] > 180 and not x['wholesale']], key=lambda x: -(x['stock'] * (x['cost_mru'] or 0)))
    thin = sorted([x for x in store if x['margin'] is not None and x['margin'] < 0.15 and (x['stock'] > 0 or x['u60'] > 0)], key=lambda x: x['margin'])
    w('## 16. Products to stop buying, and lines to review before the next order')
    w('')
    w(f"Dead stock: {facts['dead_stock']['lines']} lines with stock have not sold since {d['history_start']}: {n(facts['dead_stock']['units'])} units, "
      f"{n(facts['dead_stock']['value_cost_mru'])} MRU at cost. Overstock: {facts['overstock']['lines']} lines carry more than 180 days of cover. Neither list is funded.")
    w('')
    w(tbl(['SKU', 'Product', 'Supplier', 'On hand', 'Value at cost MRU', 'In catalogue since'], [[x['sku'], x['name'][:50], x['supplier'] or '—', x['stock'], n(x['stock'] * (x['cost_mru'] or 0)), x['created']] for x in dead[:25]]))
    w('')
    w(tbl(['SKU', 'Product', 'On hand', 'Per week', 'Days cover', 'Value at cost MRU'], [[x['sku'], x['name'][:50], x['stock'], x['weekly'], n(x['days_cover']), n(x['stock'] * (x['cost_mru'] or 0))] for x in over[:25]]))
    w('')
    if thin:
        w('Landed margin below 15 percent (reprice before reordering):')
        w('')
        w(tbl(['SKU', 'Product', 'Cost MRU', 'Landed cost MRU', 'Website price MRU', 'Landed margin', 'Sold', 'Buy'],
              [[x['sku'], x['name'][:45], x['cost_mru_used'], n(x['cost_mru_used'] * landed), n(x['sell_price']), f"{x['margin'] * 100:.0f}%", x['u60'], x['fund_qty'] or ''] for x in thin[:30]]))
        w('')
    slot('review_before_reorder')

    # 17
    w('## 17. Category strategy')
    w('')
    slot('category_strategy')

    # 18
    wb = facts['website']
    dw = (facts.get('delta') or {}).get('web') or {}
    w('## 18. Website recommendations')
    w('')
    w(f"The site lists {wb['products']} products, {wb['in_stock']} in stock ({wb['availability_pct']}%)."
      + (f" Since {facts['delta'].get('previous_run')}: {dw.get('went_out', 0)} went out of stock, {dw.get('came_back', 0)} came back, "
         f"{dw.get('added', 0)} listings were added ({dw.get('added_without_stock', 0)} without stock)." if dw else '')
      + f" {ig['price_mismatch']} products show a different price online from the register; {ig['not_on_website']} Loyverse items are not on the site.")
    w('')
    slot('website')

    # 19
    w('## 19. Verification checklist and next steps')
    w('')
    items = []
    for q in questions:
        items.append(f"Answer: {q['question']}")
    if ex.get('lines'):
        items.append(f"Walk the expiry list ({L.rel(run.doc_path('expiry', ''))}): {ex['lines']} lines tagged {ex.get('cutoff')} or earlier; correct tags in Loyverse as lots are verified.")
    for f in facts.get('flagship') or []:
        if f['condition_active'] and f['fund_qty']:
            items.append(f"SKU {f['sku']} ({f['name']}): {f['note']}.")
    new_lines = [e for e in E['priority'] + E['picture_extra'] if e['sku'] == '(new)' and e['usd']]
    if new_lines:
        items.append('Create Loyverse SKUs before receipt for: ' + '; '.join(short(e.get('label') or e['note']) for e in new_lines) + '.')
    nocost = [x for x in store if x['need'] > 0 and not x['cost_usd'] and (x['u60'] >= 5 or 'rank60' in x)]
    if nocost:
        items.append('Enter Loyverse costs (needed to fund them): ' + ', '.join(f"{x['sku']} {short(x['name'], 30)}" for x in nocost[:12]) + '.')
    for i, t in enumerate(items, 1):
        w(f'{i}. {t}')
    w('')
    slot('checklist')
    w('---')
    w('')
    w(f"Run {run.date} ({run.cfg.get('kind')}). {facts['run']['receipts']} receipts, {facts['run']['loyverse_items']} Loyverse items, {facts['run']['website_products']} website products. "
      f"Model files in {L.rel(run.model_path('x').parent)}: forecast.csv (all lines), envelope.json (priority list and screenshots), facts.json (figures for the narrative).")
    text = '\n'.join(out) + '\n'
    return text, lint(run, slots, '\n'.join(comp), facts)


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['run', *sys.argv[1:], '--only', 'report']))
