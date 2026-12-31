#!/usr/bin/env python3
"""FROZEN generator of docs/americas-stores/purchasing-report-2026-09-07.md (the 7 September 2026 report).

Kept byte-for-byte so that report can be regenerated and verified: `storectl.py verify --date 2026-09-07`.
Its prose quotes figures of that day; do not use it for new runs (they use make_report.py, the v2 report).
Only the input/output paths and the footer timestamp now come from the run config."""
import json, os, collections, datetime as dt
from storelib import read_json


def render(run):
    F = read_json(run.model_path('forecast.json')); E = read_json(run.model_path('envelope.json')); SM = read_json(run.model_path('forecast_summary.json'))
    M = read_json(run.model_path('master.json')); S = {x['sku']: x for x in F}
    rec = run.receipts()
    P = read_json(run.src('woocommerce', 'products'))
    FX = 40.0
    store = [x for x in F if not x['wholesale']]
    top = sorted([x for x in F if 'rank60' in x], key=lambda x: x['rank60'])
    funded = sorted([x for x in F if x['fund_qty']], key=lambda x: -x['fund_usd'])
    n = lambda v: f"{v:,.0f}"; u = lambda v: f"{v:,.2f}"
    def esc(s): return str(s).replace('|', '/')
    def tbl(head, rows):
        o = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
        o += ['| ' + ' | '.join(esc(c) for c in r) + ' |' for r in rows]
        return '\n'.join(o)
    L = []; w = L.append

    # ------------------------------------------------------------------ figures
    sales60 = [r for r in rec if r['receipt_type'] == 'SALE' and '2026-07-09' <= r['receipt_date'][:10] <= '2026-09-07']
    rev60 = sum(r['total_money'] for r in sales60); units60 = sum(l['quantity'] for r in sales60 for l in r['line_items'])
    cogs60 = sum((l.get('cost_total') or 0) for r in sales60 for l in r['line_items'])
    months = collections.defaultdict(lambda: [0, 0.0, 0])
    for r in rec:
        if r['receipt_type'] == 'SALE': k = r['receipt_date'][:7]; months[k][0] += 1; months[k][1] += r['total_money']; months[k][2] += sum(l['quantity'] for l in r['line_items'])
    weeks = collections.defaultdict(lambda: [0, 0.0, 0])
    for r in sales60:
        k = (dt.date.fromisoformat(r['receipt_date'][:10]) - dt.date(2026, 7, 9)).days // 7; weeks[k][0] += 1; weeks[k][1] += r['total_money']; weeks[k][2] += sum(l['quantity'] for l in r['line_items'])
    pay = collections.Counter()
    for r in sales60:
        for p in r['payments']: pay[p['name']] += p['money_amount']
    instock = [x for x in F if x['stock'] > 0]
    dead = [x for x in F if x['stock'] > 0 and x['uall'] == 0]
    over = [x for x in F if x['stock'] > 0 and x['rate'] > 0 and x['days_cover'] > 180 and not x['wholesale']]
    neg = [x for x in M if x['in_stock'] is not None and x['in_stock'] < 0]
    nocost = [x for x in F if not x['cost_mru'] and (x['stock'] > 0 or x['u60'] > 0)]
    noprice = [x for x in M if not x['price_mru']]
    nosup = [x for x in F if not x['supplier'] and x['u60'] > 0]
    mismatch = [x for x in M if x['woo_id'] != '' and x['price_mru'] is not None and float(x['price_mru']) != x['woo_price']]
    negmargin = [x for x in F if x['margin'] is not None and x['margin'] < 0 and (x['stock'] > 0 or x['u60'] > 0)]
    stockouts = [x for x in store if x['u60'] > 0 and x['stock'] <= 0]
    expired = [x for x in F if x['expiry_tag'] and x['stock'] > 0 and x['expiry_tag'][:4].isdigit() and (x['expiry_tag'][:4] < '2026' or (x['expiry_tag'][:4] == '2026' and int(x['expiry_tag'][5:]) <= 9))]
    reused = [('10592', 'Assured 5-blade razors', 'Hair Chemist Batana trio'), ('10657', 'Excedrin Extra Strength 4 ct', 'Great Value decaf black tea'), ('10607', 'Power Stick Intensity', 'Goya Sazón'), ('10666', 'Thera pain relief cream', 'Great Value French Vanilla cappuccino'), ('10662', 'E-Circuit AAA batteries', 'Great Value decaf iced tea'), ('10196', 'Halls', 'Great Value classic roast instant coffee'), ('10660', 'Quality Plus anti-diarrheal', 'Great Value cold brew iced tea')]
    cat = collections.defaultdict(lambda: dict(skus=0, instock=0, units=0, u60=0, r60=0.0, sold=0, so=0, need=0, fund=0.0))
    for x in F:
        for key in [(x['woo_parent'] or '(not on website)', ''), (x['woo_parent'] or '(not on website)', x['woo_sub'] or '(no subcategory)')]:
            a = cat[key]; a['skus'] += 1; a['u60'] += x['u60']; a['r60'] += x['r60']; a['fund'] += x['fund_usd']
            if x['stock'] > 0: a['instock'] += 1; a['units'] += x['stock']
            if x['u60'] > 0: a['sold'] += 1
            if x['u60'] > 0 and x['stock'] <= 0: a['so'] += 1
            if x['need'] > 0 and not x['wholesale']: a['need'] += 1
    def proj(x, days): return max(x['stock'] + x['incoming'] - x['rate'] * days, 0)
    sup = collections.defaultdict(list)
    for x in funded: sup[x['supplier'] or 'Unassigned (supplier to be chosen)'].append(x)
    env_p = E['priority']; env_x = E['picture_extra']

    # ------------------------------------------------------------------ report
    w("# America's Stores — Purchasing Report, sailing after MAERSK PITTSBURGH (7 September 2026)\n")
    w("**Status: FINAL, built from live Loyverse and WooCommerce data pulled on 7 September 2026.** This report replaces the provisional analysis of the same date (`PROVISIONAL-purchasing-2026-09-07.md`), which was built from the 22 June export and projected most stock to zero. The live data show a materially different picture: the two Colgate lines that dominated the provisional shortlist are in stock today, and the real gaps are in oral care accessories, deodorants, Dollar Tree hair care and the Burlington Crest Scope range. Nothing in Loyverse or WooCommerce was modified; every call was a read.\n")
    w("All money is shown in Mauritanian ouguiya (MRU) as recorded in Loyverse and in US dollars at 40 MRU per USD. Loyverse costs are purchase prices in the USA; they do not include ocean freight, customs or handling, so every margin in this report is a **landed margin**: the owner confirmed on 7 September that freight and duty add 10 percent to goods value, and that figure is applied to every cost.\n")

    # 1
    w("## 1. Decision summary\n")
    w(f"The PITTSBURGH cut-off has passed for store goods; the owner confirmed on 7 September that this purchase loads on the following vessel, which at the observed two-week cadence lands in Nouakchott about 19 October 2026 (42 days out). The budget is 4,000 USD of goods (raised from 3,000 on 7 September), with freight and duty of about 10 percent paid on top (about 400 USD). The recommendation is to spend **{u(SM['existing_spent'])} USD on {SM['lines']} existing lines ({n(SM['units'])} units)** whose stock will not last until the purchase after this one lands (about 16 November) plus three weeks of safety, and **{u(SM['envelope'])} USD on the owner's priority list and the picture products** ({u(SM['env_priority'])} USD priority list, {u(SM['env_pictures'])} USD pictures). Total {u(SM['total'])} USD. The purchase is split across Sam's Club ({u(sum(x['fund_usd'] for x in sup.get('SAMS CLUB', [])))} USD), Dollar Tree ({u(sum(x['fund_usd'] for x in sup.get('DOLLAR TREE', [])))} USD) and Burlington ({u(sum(x['fund_usd'] for x in sup.get('Burlington', [])))} USD), with the balance on lines whose supplier is not recorded.\n")
    w("Five decisions matter more than any single line item:\n")
    w(f"1. **Do not restock Colgate MaxFresh 206 g beyond a half-order.** There are 343 tubes in stock (53 days of cover) and at 150 MRU the line earns {S['10043']['margin']*100:.0f} percent after the 10 percent landing cost: the number one unit seller is sold at cost. It is funded at {S['10043']['fund_qty']} units, a two-week slice, on one condition: the retail price moves to 200 MRU before the order is placed. If the price stays at 150 MRU, do not buy it; the 343 tubes last until about 30 October and the following purchase can restock it.")
    w(f"2. **Colgate Anticavity 226 g is the real priority and will be empty before this purchase lands.** 126 in stock against 28 a week; it runs out around 8 October, eleven days before the vessel arrives. {S['10005']['fund_qty']} units are funded; the only way to avoid the gap is to buy at Sam's Club immediately and put the cases on PITTSBURGH if the warehouse can still take them, or to accept the eleven days.")
    w(f"3. **The oral care accessories and deodorant gaps are wide.** {sum(1 for x in top if x['stock']+x['incoming']<x['rate']*SM['h_arrive'])} of the Top 100 will be out of stock before this purchase lands on 19 October even after SELETAR is received, and {sum(1 for x in top if x['stock']<=0)} are out today. Arm & Hammer towelettes, Grin Kiddo flossers, Lady Speed Stick, Brush Buddies toothpaste, the four Crest Scope One sprays, Dove Men and Gillette antiperspirants are all at zero.")
    w("4. **Stop buying into overstock.** 193 lines (2,545 units, about 401,000 MRU at cost) have not sold once since 4 May, and a further 137 lines carry more than 180 days of cover. Section 16 lists them. Nothing on those lists is funded.")
    w("5. **The website mirrors Loyverse exactly, so the website problem is a stock problem.** 430 of 929 products (46 percent) show out of stock. Fixing availability on the lines in section 11 lifts the site more than any redesign would.\n")

    # 2
    w("## 2. Sources, windows and assumptions\n")
    w(tbl(['Source', 'What was pulled', 'Records'], [
        ['Loyverse API (read-only)', 'merchant, store, categories, suppliers, payment types, items with variants, inventory levels', f"{len(M)} items, {len(M)} variants, 1 store"],
        ['Loyverse API (read-only)', 'all receipts since 1 May 2026 (first receipt found is 4 May)', f"{len(rec)} receipts ({sum(1 for r in rec if r['receipt_type']=='REFUND')} refunds), 4 May to 5 Sep 2026"],
        ['WooCommerce Store API (public)', 'products (10 pages), categories', f"{len(P)} products, 50 categories, 0 variable products"],
        ['Repository', 'incoming SELETAR lots (Dollar Tree orders of 1 July, Sam\'s in-club receipt of 21 August)', '38 lines'],
        ['Owner', 'priority list and 16 pictures supplied on 7 September', '24 + 16 items'],
    ]))
    w("\nRaw JSON is committed under `data/loyverse/` and `data/woocommerce/`; the joined table is `data/americas-stores/master.csv`, the model output is `forecast.csv`, and the three scripts (`build_master.py`, `forecast.py`, `make_report.py`) regenerate everything.\n")
    w(tbl(['Assumption', 'Value', 'Reason'], [
        ['Sales window', '9 Jul to 7 Sep 2026 (61 days, last receipt 5 Sep)', 'as briefed'],
        ['Demand rate', 'units in window ÷ 61 days; for lines at zero stock, units ÷ days the line was actually available (capped at 1.5× the raw rate)', 'a line that sold out on 25 August did not stop selling because demand fell'],
        ['Lines with no sales in the window but sales in May–June and zero stock', 'May–June units ÷ days available', 'the Crest Scope One sprays and Colgate Baking Soda were sold out before 9 July'],
        ['Arrival of this purchase', 'about 19 Oct 2026 (42 days)', 'owner: the purchase loads on the vessel after PITTSBURGH; two-week cadence observed (22 Jun, 20 Jul, 3 Aug, 21 Sep, 5 Oct)'],
        ['Coverage horizon', '91 days from 7 Sep (through 7 Dec)', 'the purchase after this one lands about 16 Nov at the four-week purchasing cadence, plus 21 days safety stock'],
        ['Safety stock', '21 days on every line', 'assumption; the owner has not set a figure. Each week added or removed moves the fast movers by about 7 percent of their 91-day need'],
        ['Landed cost', 'goods cost × 1.10', 'owner: freight and duty are 10 percent of goods value'],
        ['Urgency', 'URGENT = stock + SELETAR incoming runs out before 19 Oct; HIGH = before 16 Nov; MEDIUM = before 7 Dec', '—'],
        ['Exchange rate', '40 MRU per USD', 'Loyverse costs are in MRU'],
        ['Budget', '4,000 USD of goods; freight and duty are paid separately', 'confirmed by the owner, 7 September (raised from 3,000)'],
        ['Wholesale lines excluded', 'Equal 1000-ct, Splenda 1000-ct and Stevia 500-ct, purified water (two SKUs), paper towels', 'bulk stock (3,775 bottles of water, 860 rolls) is not store demand'],
        ['Generic "Article" line excluded', 'SKU 10224', '194 units and 39,500 MRU in 60 days with no product identity'],
        ['Secret deodorant cost', '135 MRU (June export)', 'Loyverse now shows 43.5 MRU, which is not a Sam\'s Club price'],
        ['Funding rule', 'four-week slices in priority order; lines under 15 percent margin get one two-week slice; Dollar Tree in multiples of 12; lines needing fewer than 6 units are not funded unless in the Top 100', 'spreads money across lines instead of sinking it into one'],
    ]))
    w("")

    # 3
    w("## 3. Data integrity\n")
    w("The inventory is far cleaner than the June export suggested: only three lines are negative (against 41 in June) and the website stock flags agree with Loyverse on every one of the 929 products. The remaining problems are in master data, not in counts.\n")
    w(tbl(['#', 'Finding', 'Evidence', 'Consequence'], [
        ['1', 'Loyverse categories are used as expiry dates', f"52 of 56 categories are dates (2024/11 … 9/2029); 570 items carry one, 302 carry none, and only 74 sit in Health, Home, GROCERY or COSMETICS", 'Category reporting inside Loyverse is impossible; this report uses the website categories instead'],
        ['2', 'Stock tagged with a past expiry month', f"{len(expired)} in-stock lines ({n(sum(x['stock'] for x in expired))} units, {n(sum(x['stock']*(x['cost_mru'] or 0) for x in expired))} MRU at cost) carry a tag of 2026/09 or earlier, including Colgate MaxFresh 10043 (343 units, 2026/08), Colgate Anticavity 10005 (126, 2026/06), Brush Buddies toothbrush 344227 (105, 2025/11), Canada Dry (94, 2025/07), Scope Outlast mouthwash (49, 2025/11)", 'Full list in `expiry-check-2026-09-07.md`. The owner confirmed on 7 September that the tags on the two Colgate tubes are stale, not real, so the 343 + 126 tubes are counted as saleable. The remaining lines, above all the single-lot 2025 beverages and candy, still need a shelf check. Expiry tags must be read in every future session'],
        ['3', 'Generic "Article" sales', '194 units / 39,500 MRU in the 60-day window (5.7 percent of revenue), 481 units since May, at prices from 30 to 2,400 MRU', 'Those sales belong to real products whose stock is not being decremented; cashiers must scan or search, never ring "Article"'],
        ['4', 'SKU numbers reused for different products', 'seven June SKUs now name other products: ' + '; '.join(f"{a} ({b} → {c})" for a, b, c in reused), 'History attached to those SKUs is polluted; the Dollar Tree lines now carry their DT item codes, which is the right fix. Never reuse a SKU'],
        ['5', 'Missing costs', f"{len([x for x in F if not x['cost_mru']])} items have no cost; {len(nocost)} of them have stock or recent sales, including Kirkland minoxidil (top revenue line, 88,500 MRU in 60 days), Equal 500-ct (35,800 MRU), Dr Pepper, Alkaline water, Pepto Bismol", 'Margin unknown on the top revenue line; these lines cannot be budgeted'],
        ['6', 'Cost entered per case instead of per unit', 'Via Natural Vitamin E oil cost 625 vs price 100; Seven Brands charcoal toothbrush 347.62 vs 200; Wizard odor eliminator 750 vs 200; Febreze 500 vs 150; Emergen-C 888 vs 500; Delta Home hand soap 63 vs price 10; magnesium glycinate 10099 cost 9,894', f"{len(negmargin)} lines show negative margin; they are excluded from funding until corrected"],
        ['7', 'Price mismatch between Loyverse and the website', f"{len(mismatch)} products; examples: Wise chips 200 vs 20, Olay Rose Water bar 750 vs 75, Delta Home hand soap 10 vs 100, Power Flex bags 10,008 vs 1,000, coconut oil 800 vs 500, Johnson's baby lotion 200 vs 600", 'Customers see one price online and pay another in the store; the 10× errors are keying mistakes'],
        ['8', 'Missing retail price', f"{len(noprice)} items, including Dove Men bar soap 10166 (190 in stock, 28 sold in 60 days at 55 MRU cost), Aleve (86 in stock), Vaseline Aloe jelly (133), USB wall charger (346)", 'These sell at whatever the cashier types'],
        ['9', 'No supplier recorded', f"491 items; {len(nosup)} of them sold in the last 60 days", 'Shopping lists in section 13 carry an "Unassigned" block that the buyer must place'],
        ['10', 'Negative stock', '; '.join(f"{x['sku']} {x['name'][:40]} ({x['in_stock']})" for x in neg), 'Three lines; sales were rung before receipt'],
        ['11', 'Names with typos on the website', '"63 oz" for 6.3 oz, "whitennig", "Pepto Bilmol", "Sinkist", "Tootbruches", "trrth", "Shampooand", "CADITIONER" (six Spanish Garden products), "uggies"', 'Search on the site fails; section 18'],
        ['12', 'SELETAR receipts have no packing list', 'Burlington PO1069/1070, Amazon PO1072/1073 and Sam\'s PO1071 exist as photographs only; the Sam\'s in-club receipt has 13 lines, 8 of which have no Loyverse SKU (Pepsi, Poppi, Takis, Goldfish, Dole, Skittles, Capri Sun exists but at zero)', 'Create the SKUs before 21 September or the goods will be sold as "Article"'],
        ['13', 'Duplicate products', 'Crest Scope mouthwash 395517 and 420561 ("Blue"); MaxFresh 10043 (206 g) and 315028 (70.8 g, 437 in stock); Firefly toothbrushes on four SKUs; three omega-3 SKUs; Power Flex bags twice', 'Split demand and overstock on one twin (315028 has 6,664 days of cover)'],
    ]))
    w("")

    # 4
    w("## 4. Current inventory\n")
    w(f"Loyverse holds {len(M)} items, of which {len(instock)} have positive stock, {sum(1 for x in F if x['stock']==0)} are at zero and three are negative. Stock on hand is {n(sum(x['stock'] for x in instock))} units valued at {n(sum(x['stock']*(x['cost_mru'] or 0) for x in instock))} MRU at cost ({u(sum(x['stock']*(x['cost_mru'] or 0) for x in instock)/FX)} USD) and {n(sum(x['stock']*(x['price_mru'] or 0) for x in instock))} MRU at retail. Bulk lines distort those totals: purified water (3,775 + 127), Tylenol two-packs (1,689 + 638), paper towels (860), Fla-Vor-Ice (784) and the USB chargers and car adapters (346 + 349 + 276) account for {n(3775+127+1689+638+860+784+346+349+276)} units on their own.\n")
    w(f"Of the {sum(1 for x in store if x['u60']>0)} store lines that sold in the last 60 days, {len(stockouts)} are at zero stock today. Of the Top 100, 25 are out today, 37 will be out before 5 October and 57 before 23 November if nothing is bought (SELETAR included). The lines below are the largest stock-outs by 60-day units.\n")
    w(tbl(['SKU', 'Product', 'Sold 60 d', 'Per week', 'Sold out since', 'SELETAR'], [[x['sku'], x['name'][:55], x['u60'], x['weekly'], x['last_sale'], x['incoming'] or ''] for x in sorted(stockouts, key=lambda x: -x['u60'])[:25]]))
    w("")

    # 5
    w("## 5. Incoming inventory\n")
    w("**MAERSK SELETAR 633E, container MRSU7070270, ETA 21 September 2026.** Dollar Tree PO1068 is itemised (24 lines, 1,446 units before the July returns of 45, 60, 264 and 195 USD, whose lines are unknown). The Sam's in-club receipt of 21 August is mapped to Loyverse where a SKU exists. Burlington and Amazon lots are not itemised and are counted as zero.\n")
    inc_rows = [[x['sku'], x['name'][:50], x['incoming'], x['stock'], x['weekly'], x['days_cover'], x['priority']] for x in sorted([x for x in F if x['incoming']], key=lambda x: -x['incoming'])]
    w(tbl(['SKU', 'Product', 'Incoming', 'Stock now', 'Per week', 'Days cover after receipt', 'Priority'], inc_rows))
    w("\nAriZona (5 cases, 120 bottles, flavour unknown), Pepsi 36-can (3), Poppi (10 cases), Takis, Goldfish 36-ct, Dole pineapple (6 cases), Skittles fun size and bath tissue have no Loyverse SKU or no flavour split and are not netted. The three AriZona lines are therefore placed on hold rather than funded; if the 120 bottles are Fruit Punch, Mucho Mango and Watermelon, they cover about 8 weeks of the three lines combined.\n")
    w("**MAERSK PITTSBURGH 636E (already at the warehouse):** Equal 1000-ct orders 268–278 (about 1,504 boxes) and 19 packs of Member's Mark paper towels. Equal 1000-ct has 133 boxes in the store today (270 days of store cover); this is wholesale volume and is outside the store budget.\n")

    # 6
    w("## 6. Projected inventory\n")
    w("Projection for the Top 100 without any new purchase, with SELETAR received on 21 September. Units are rounded; a zero means the line is expected to be empty on that date.\n")
    w(tbl(['#', 'SKU', 'Product', 'Stock now', '+SELETAR', 'Per week', 'At 5 Oct', 'At 19 Oct (arrival)', 'At 16 Nov', 'At 7 Dec', 'Priority'], [[x['rank60'], x['sku'], x['name'][:45], x['stock'], x['incoming'] or '', x['weekly'], n(proj(x, 28)), n(proj(x, 42)), n(proj(x, 70)), n(proj(x, 91)), x['priority']] for x in top]))
    w("")

    # 7
    w("## 7. Category availability\n")
    w("Categories are the website's nine parent categories; stock and sales are Loyverse. Availability is the share of SKUs with positive stock. Oral Care produces 29 percent of 60-day store revenue from 8 percent of the SKUs and has the worst availability of the large categories.\n")
    parents = [k for k in cat if k[1] == '']
    w(tbl(['Category', 'SKUs', 'In stock', 'Availability', 'Units on hand', 'SKUs sold 60 d', 'Units 60 d', 'Revenue 60 d MRU', 'Sold-out lines', 'Lines needing stock', 'Funded USD'], [[k[0], a['skus'], a['instock'], f"{a['instock']*100//max(a['skus'],1)}%", n(a['units']), a['sold'], a['u60'], n(a['r60']), a['so'], a['need'], u(a['fund'])] for k, a in sorted(((k, cat[k]) for k in parents), key=lambda kv: -kv[1]['r60'])]))
    w("")

    # 8
    w("## 8. Subcategory availability\n")
    subs = sorted([(k, cat[k]) for k in cat if k[1] != ''], key=lambda kv: (kv[0][0], -kv[1]['r60']))
    w(tbl(['Category', 'Subcategory', 'SKUs', 'In stock', 'Availability', 'Units 60 d', 'Revenue 60 d MRU', 'Sold-out lines', 'Lines needing stock', 'Funded USD'], [[k[0], k[1], a['skus'], a['instock'], f"{a['instock']*100//max(a['skus'],1)}%", a['u60'], n(a['r60']), a['so'], a['need'], u(a['fund'])] for k, a in subs]))
    w("\nThe weakest shelves relative to their sales are Deodorants & Body Sprays (44 percent available, 6 of 13 selling lines sold out), Toothbrushes (34 percent), Floss & Oral Accessories (36 percent, 63 units sold from two lines), Mouthwash & Breath (43 percent, 5 sold out) and Snacks (26 percent available but 538 units sold from 8 lines). Face Wipes (13 percent), Makeup (33 percent), Collagen (16 percent) and Charging Cables (57 percent, 8 sold out) are weak shelves with weak sales and should not be rebuilt with this budget.\n")

    # 9
    w("## 9. Sales, 9 July to 7 September 2026\n")
    w(f"In the 61-day window the store issued {len(sales60)} sale receipts for {n(units60)} units and {n(rev60)} MRU ({u(rev60/FX)} USD), an average basket of {n(rev60/len(sales60))} MRU. Cost of goods recorded on the receipts was {n(cogs60)} MRU, a gross margin of {100*(rev60-cogs60)/rev60:.0f} percent, but that figure is flattered by the lines with no cost (minoxidil, Equal 500-ct and \"Article\" alone are {n(88500+35800+39500)} MRU of revenue with zero recorded cost). Excluding them, the recorded gross margin is about {100*(rev60-88500-35800-39500-cogs60)/(rev60-88500-35800-39500):.0f} percent before freight and duty.\n")
    w(tbl(['Month', 'Receipts', 'Units', 'Revenue MRU', 'Average basket MRU'], [[k, v[0], n(v[2]), n(v[1]), n(v[1]/v[0])] for k, v in sorted(months.items())]))
    w("\nJuly was the best month on record in this data set and August fell 44 percent from it; the weekly series shows the drop starting in the week of 6 August and holding at about half of July's level since. That coincides with the stock-outs in section 4 (the Crest Scope One sprays, Wise chips, Coca-Cola, BodyArmor, Gillette and Colgate Total all sold out between 11 and 28 July).\n")
    w(tbl(['Week from', 'Receipts', 'Units', 'Revenue MRU'], [[(dt.date(2026, 7, 9) + dt.timedelta(days=7*k)).isoformat(), v[0], n(v[2]), n(v[1])] for k, v in sorted(weeks.items())]))
    w("\nPayments in the window: " + ', '.join(f"{k} {n(v)} MRU" for k, v in pay.most_common()) + ". Website orders were three receipts (5 units) in the whole period since May; the website is a catalogue, not a sales channel.\n")
    w("Top 25 lines by revenue in the window:\n")
    w(tbl(['SKU', 'Product', 'Units', 'Revenue MRU', 'Recorded margin', 'Stock', 'Days cover'], [[x['sku'], x['name'][:50], x['u60'], n(x['r60']), (f"{100*(x['r60']-x['cogs60'])/x['r60']:.0f}%" if x['r60'] else ''), x['stock'], x['days_cover'] if x['days_cover'] < 9999 else '—'] for x in sorted(F, key=lambda x: -x['r60'])[:25]]))
    w("")

    # 10
    w("## 10. Demand forecast\n")
    pc = collections.Counter(x['priority'] for x in store if x['u60'] > 0 or x['uall'] > 0)
    w(f"Across the {sum(pc.values())} store lines with any sales since May, {pc['URGENT']} are URGENT (empty before this purchase lands on 19 October), {pc['HIGH']} are HIGH (empty before the following purchase lands about 16 November), {pc['MEDIUM']} are MEDIUM and {pc['OK']} are covered through 7 December. Buying every unit of every need would cost about {u(sum(x['need']*x['cost_usd'] for x in store if x['need']>0 and x['cost_usd']))} USD, more than twice the budget, which is why the funding rule spreads four-week slices across lines in priority order instead of filling the first line to the horizon.\n")
    w("The rate basis column in section 11 states how each line's demand was measured. Lines at zero stock are measured over the days they were actually on the shelf, capped at one and a half times the raw window rate; the cap matters for Wise chips (44 units in the first week of July then nothing), Colgate Total, Gillette and the Crest Scope One sprays, all of which would otherwise be projected at unrealistic rates.\n")
    w("Seasonality cannot be measured from four months of receipts. Two effects are visible and were not modelled: the July peak in cold drinks and candy (Sour Patch 261 in June, 151 in July, 77 in August) and the August collapse that follows the stock-outs. Demand for the beverage lines should be re-read once SELETAR's Coca-Cola, Pepsi, Sprite, Dr Pepper and AriZona are on the shelf.\n")

    # 11
    w("## 11. Top 100 with recommended quantities\n")
    w(f"Ranked by units sold in the window (store lines only; the six wholesale lines and \"Article\" are excluded). The Top 100 sold {n(sum(x['u60'] for x in top))} of {n(sum(x['u60'] for x in store))} store units ({100*sum(x['u60'] for x in top)/sum(x['u60'] for x in store):.0f} percent) and {n(sum(x['r60'] for x in top))} of {n(sum(x['r60'] for x in store))} MRU. \"Need\" is 91-day demand less stock and SELETAR incoming. \"Margin\" is the landed margin at the website price after the 10 percent freight and duty. \"Buy\" is the funded quantity. {sum(1 for x in top if x['fund_qty'])} of the 100 are funded; the rest are either covered, on hold, or blocked by a missing cost.\n")
    w(tbl(['#', 'SKU', 'Product', 'Supplier', 'Subcategory', 'Stock', 'SELETAR', 'Sold 60 d', 'Per wk', 'Days cover', 'Need', 'Priority', 'Cost USD', 'Landed margin', 'Buy', 'USD', 'Note'],
          [[x['rank60'], x['sku'], x['name'][:48], x['supplier'] or '—', x['woo_sub'][:22], x['stock'], x['incoming'] or '', x['u60'], x['weekly'], x['days_cover'] if x['days_cover'] < 9999 else '—', x['need'] or '', x['priority'], (u(x['cost_usd']) if x['cost_usd'] else '—'), (f"{x['margin']*100:.0f}%" if x['margin'] is not None else '—'), x['fund_qty'] or '', (u(x['fund_usd']) if x['fund_usd'] else ''), x['note'][:60]] for x in top]))
    w("\nLines outside the Top 100 that are funded because they are urgent and sold at a meaningful rate before running out:\n")
    w(tbl(['SKU', 'Product', 'Supplier', 'Stock', 'Sold 60 d', 'Sold since May', 'Per wk', 'Need', 'Priority', 'Cost USD', 'Buy', 'USD'], [[x['sku'], x['name'][:48], x['supplier'] or '—', x['stock'], x['u60'], x['uall'], x['weekly'], x['need'], x['priority'], u(x['cost_usd']), x['fund_qty'], u(x['fund_usd'])] for x in sorted([x for x in funded if 'rank60' not in x], key=lambda x: -x['fund_usd'])]))
    w("")

    # 12
    w("## 12. Budget allocation\n")
    w(tbl(['Block', 'Lines', 'Units', 'USD', 'Share'], [
        ['Existing lines (section 11)', SM['lines'], n(SM['units']), u(SM['existing_spent']), f"{100*SM['existing_spent']/SM['budget']:.0f}%"],
        ['Owner priority list (section 15)', sum(1 for e in env_p if e['usd']), n(sum(e['qty'] for e in env_p if e['usd'])), u(SM['env_priority']), f"{100*SM['env_priority']/SM['budget']:.0f}%"],
        ['Picture products not otherwise funded (section 14)', sum(1 for e in env_x if e['usd']), n(sum(e['qty'] for e in env_x if e['usd'])), u(SM['env_pictures']), f"{100*SM['env_pictures']/SM['budget']:.0f}%"],
        ['Total', '', '', u(SM['total']), '100%'],
    ]))
    w("\nBy supplier (existing lines):\n")
    w(tbl(['Supplier', 'Lines', 'Units', 'USD'], [[k, len(v), n(sum(x['fund_qty'] for x in v)), u(sum(x['fund_usd'] for x in v))] for k, v in sorted(sup.items(), key=lambda kv: -sum(x['fund_usd'] for x in kv[1]))]))
    w("\nBy category (existing lines):\n")
    bc = collections.defaultdict(lambda: [0, 0, 0.0])
    for x in funded: a = bc[x['woo_parent'] or '—']; a[0] += 1; a[1] += x['fund_qty']; a[2] += x['fund_usd']
    w(tbl(['Category', 'Lines', 'Units', 'USD'], [[k, v[0], n(v[1]), u(v[2])] for k, v in sorted(bc.items(), key=lambda kv: -kv[1][2])]))
    w("\nBy priority (existing lines):\n")
    bp = collections.defaultdict(lambda: [0, 0, 0.0])
    for x in funded: a = bp[x['priority']]; a[0] += 1; a[1] += x['fund_qty']; a[2] += x['fund_usd']
    w(tbl(['Priority', 'Lines', 'Units', 'USD'], [[k, v[0], n(v[1]), u(v[2])] for k, v in sorted(bp.items(), key=lambda kv: -kv[1][2])]))
    w(f"\nThe allocation is deliberately wide: {SM['lines']} lines rather than the 35 of the provisional list, because shelf completeness for the website was the stated objective and because the two Colgate lines no longer need 1,260 USD between them. If the budget must be cut, cut from the bottom of section 15 (sports nutrition, perfume, mass gainer, 145 USD) and from the one-slice lines marked \"reprice\" in section 11 before touching any URGENT Dollar Tree or Burlington line.\n")

    # 13
    w("## 13. Supplier shopping lists\n")
    w("Each list is in descending order of value. Quantities are units as sold in the store; convert to packs at the shelf (Sam's 5-pack toothpaste, Dollar Tree case of 12 or 24, Burlington single units). Lines from the envelope (sections 14 and 15) are appended to the relevant supplier.\n")
    env_by_sup = collections.defaultdict(list)
    for e in env_p + env_x:
        if not e['usd']: continue
        s = S.get(e['sku'], {}).get('supplier') or ''
        src = e['cost_source']
        if 'Dollar Tree' in src or s == 'DOLLAR TREE': k = 'DOLLAR TREE'
        elif "Sam" in src or s == 'SAMS CLUB' or s == '': k = 'SAMS CLUB' if s in ('SAMS CLUB', '') else s
        else: k = s
        if 'Burlington' in src: k = 'Burlington'
        env_by_sup[k].append(e)
    for k, v in sorted(sup.items(), key=lambda kv: -sum(x['fund_usd'] for x in kv[1])):
        w(f"### {k} — {len(v)} lines, {n(sum(x['fund_qty'] for x in v))} units, {u(sum(x['fund_usd'] for x in v))} USD\n")
        w(tbl(['SKU', 'Product', 'Buy', 'Unit cost USD', 'Line USD', 'Priority', 'Note'], [[x['sku'], x['name'][:55], x['fund_qty'], u(x['cost_usd']), u(x['fund_usd']), x['priority'], x['note'][:50]] for x in v]))
        if env_by_sup.get(k):
            w(f"\nFrom the envelope (sections 14–15), {u(sum(e['usd'] for e in env_by_sup[k]))} USD:\n")
            w(tbl(['SKU', 'Product', 'Buy', 'Unit cost USD', 'Line USD', 'Cost basis'], [[e['sku'], (e.get('label') or e['note'] or e['name'])[:55], e['qty'], u(e['usd_each']), u(e['usd']), e['cost_source']] for e in env_by_sup[k]]))
        w("")
    for k, v in env_by_sup.items():
        if k not in sup:
            w(f"### {k} (envelope only) — {u(sum(e['usd'] for e in v))} USD\n")
            w(tbl(['SKU', 'Product', 'Buy', 'Unit cost USD', 'Line USD', 'Cost basis'], [[e['sku'], (e.get('label') or e['note'] or e['name'])[:55], e['qty'], u(e['usd_each']), u(e['usd']), e['cost_source']] for e in v])); w("")
    w("The \"Unassigned\" block holds lines that sell but have no supplier in Loyverse (Degree Cool Rush, One A Day Men's, Firefly toothbrushes, Equal 100-ct, Sunkist, Hershey's zero sugar). Degree and One A Day are Sam's Club or Walmart lines; Firefly is Dollar Tree; Equal 100-ct is Sam's. Record the supplier at receipt.\n")

    # 14
    w("## 14. The 16 picture products\n")
    rows = []
    for num, label, sku, rec_ in E['pictures']:
        x = S.get(sku) if sku else None
        rows.append([num, label, sku or 'none', (x['stock'] if x else '—'), (x['incoming'] if x else '—'), (x['u60'] if x else '—'), (x['uall'] if x else '—'), (x['priority'] if x else 'new'), (x['fund_qty'] if x and x['fund_qty'] else ''), rec_])
    w(tbl(['Picture', 'Product', 'Loyverse SKU', 'Stock', 'SELETAR', 'Sold 60 d', 'Sold since May', 'Priority', 'Buy (main list)', 'Recommendation'], rows))
    w(f"\nEight of the sixteen pictures are existing lines with history. Six of those are funded in the main list (Colgate Total {S['10336']['fund_qty']}, sponges {S['207665']['fund_qty']}, Crest Outlast {S['10157']['fund_qty']}, bath towels {S['10029']['fund_qty']}, Degree Cool Rush {S['10158']['fund_qty']}, Colgate Baking Soda 5 oz {S['240096']['fund_qty']} in place of the 8 oz). The three AriZona and Coca-Cola pictures are covered or on hold because of SELETAR. The five with no history (Optic White Stain Fighter, omega-3, floss picks, tongue scrapers, Zig Zag toothbrush) are funded from the picture envelope at {u(sum(e['usd'] for e in E['picture_extra_a']))} USD:\n")
    w(tbl(['SKU', 'Product', 'Buy', 'Unit USD', 'Line USD', 'Cost basis', 'Note'], [[e['sku'], e['note'][:45], e['qty'], u(e['usd_each']), u(e['usd']), e['cost_source'], (e['name'][:40] if e['name'] else '')] for e in E['picture_extra_a']]))
    w("\n**Second set of 16 screenshots (received 7 September; website listings marked with red crosses).** The owner has stated that every product shown is urgent and that the red crosses carry no meaning. Products are matched to Loyverse by name, size and price; where no SKU exists the line is flagged rather than guessed.\n")
    w(tbl(['Image', 'Product as shown', 'Loyverse SKU', 'Match', 'Stock', 'Sold 60 d', 'Sold since May', 'Recommendation'], [[num, label, sku or 'none', match, (S[sku]['stock'] if sku and sku in S else '—'), (S[sku]['u60'] if sku and sku in S else '—'), (S[sku]['uall'] if sku and sku in S else '—'), rec_] for num, label, sku, match, rec_ in E['pictures_b']]))
    w(f"\nFunded from the envelope for this set, {u(sum(e['usd'] for e in E['picture_extra_b']))} USD:\n")
    w(tbl(['SKU', 'Product', 'Buy', 'Unit USD', 'Line USD', 'Cost basis'], [[e['sku'], e['note'][:60], e['qty'], u(e['usd_each']), u(e['usd']), e['cost_source']] for e in E['picture_extra_b']]))
    w("\nThree of the sixteen are unmatched and flagged: the Colgate Optic White Stain Fighter and Crest + Scope tubes (no SKU exists; both are funded as new lines) and the Member's Mark disinfecting wipes 4-pack (only single canisters exist in Loyverse). Image 11 is a vehicle record from the Afimex Logistics system, not a store product. Two lines are not funded despite the owner's urgency because the stock on hand already exceeds demand: Pantene 3-in-1 (7 in stock, 3 sold in 60 days) and Shea Moisture Curl Smoothie (7 in stock, none sold since May); if the shelf count is wrong, both are Sam's Club lines at about 9 and 20 USD.\n")
    w("The red marks on the pictures were treated as carrying no meaning, per the owner's instruction. Two pictures deserve a warning: the omega-3 softgels exist under three SKUs (10131, 10548, 10630) with one unit in stock and zero sales since May, and the Colgate Sparkling White 8 oz (10500) has never sold while the Dollar Tree 5 oz sold 37 in May–June at a third of the cost.\n")

    # 15
    w("## 15. Owner priority list\n")
    w(f"The list is taken in the order given. Where a Loyverse SKU exists its cost was used; estimates are marked and must be replaced with the shelf price at purchase. Total {u(SM['env_priority'])} USD for {n(sum(e['qty'] for e in env_p))} units on {sum(1 for e in env_p if e['usd'])} lines; Secret and Colgate Total are funded in the main list at no charge to the envelope.\n")
    w(tbl(['Priority item', 'Loyverse SKU', 'Stock', 'Sold 60 d', 'Sold since May', 'Buy', 'Unit USD', 'Line USD', 'Cost basis', 'Note'], [[e['label'], e['sku'], (e['stock'] if e['stock'] is not None else '—'), (e['u60'] if e['u60'] is not None else '—'), (e['uall'] if e['uall'] is not None else '—'), e['qty'] or '—', (u(e['usd_each']) if e['usd_each'] else '—'), (u(e['usd']) if e['usd'] else '—'), e['cost_source'], e['note'][:90]] for e in env_p]))
    w("\nEvery item on the list is funded, as the owner confirmed on 7 September. Two of them are funded against stock that has not moved: vitamin D (21 Nature Made D3 and 10 People's Choice D3 in stock, one sold since May) and Vaseline (191 jars of the 50 ml jelly in stock across two SKUs, none sold in 60 days); both get token quantities so that the new size or brand can be tested without adding to the pile. Goldfish is covered by the 36-count already on SELETAR, so the Cheez-It line carries that entry. Eight of the existing SKUs on the list have zero sales since May because they have been out of stock the whole time (Quaker, Crest Pro-Health Advanced, magnesium, creatine, One A Day Women's, TRESemmé, Dove shampoo, Cheez-It), and Head & Shoulders 2-in-1 and Crest 3D White sold one and two; the quantities are therefore starter quantities, not forecasts. The 1,000-to-2,500 MRU price band (protein, creatine, mass gainer, One A Day, magnesium) has sold 9 units across all supplements in 60 days; that is why sports nutrition is funded at one unit each.\n")

    # 16
    w("## 16. Products to stop buying, and lines to review before the next order\n")
    w(f"**Dead stock.** {len(dead)} lines with positive stock have not sold once since 4 May: {n(sum(x['stock'] for x in dead))} units, {n(sum(x['stock']*(x['cost_mru'] or 0) for x in dead))} MRU at cost ({u(sum(x['stock']*(x['cost_mru'] or 0) for x in dead)/FX)} USD). None is funded. The 25 most valuable:\n")
    w(tbl(['SKU', 'Product', 'Supplier', 'Stock', 'Cost MRU', 'Value at cost MRU', 'In catalogue since'], [[x['sku'], x['name'][:50], x['supplier'] or '—', x['stock'], x['cost_mru'] or '—', n(x['stock']*(x['cost_mru'] or 0)), x['created']] for x in sorted(dead, key=lambda x: -(x['stock']*(x['cost_mru'] or 0)))[:25]]))
    w(f"\n**Overstock.** {len(over)} store lines carry more than 180 days of cover at their current rate. The 25 largest by value:\n")
    w(tbl(['SKU', 'Product', 'Stock', 'Per week', 'Days cover', 'Value at cost MRU'], [[x['sku'], x['name'][:50], x['stock'], x['weekly'], n(x['days_cover']), n(x['stock']*(x['cost_mru'] or 0))] for x in sorted(over, key=lambda x: -(x['stock']*(x['cost_mru'] or 0)))[:25]]))
    w("\n**Stop buying (category level).** Charging cables and chargers: 78 SKUs, 1,334 units in stock, 41 units sold in 60 days, 12 of the selling lines already out; the 998 chargers and adapters in stock are twelve years of demand at the current rate. Spanish Garden and Hair Chemist salon-size hair care: 22 sets and 61 shampoo SKUs at 300–850 MRU cost, 118,540 MRU of shampoo revenue in the window came mostly from the Dollar Tree ProSilk range at 63 MRU cost and from minoxidil, not from these. Makeup, face wipes and serums: 48 SKUs, 9 units sold. Philips Sonicare at 5,000 MRU cost and 5,000 MRU price: four units, zero margin, zero sales. Colgate MaxFresh 70.8 g (315028): 437 units, half a unit a week.\n")
    w("**Review before reordering.**\n")
    w(tbl(['SKU', 'Product', 'Issue'], [
        ['10043', 'Colgate MaxFresh 206 g', 'landed margin 0 percent at 150 MRU (cost 136 + 10 percent = 150); the #1 unit seller is sold at cost. Move to 200 MRU (landed margin 25 percent); funded at a half-order only'],
        ['778151', 'Kirkland minoxidil 6-pack', 'Top revenue line (88,500 MRU in 60 days), 36 in stock (54 days), no cost recorded. Costco sells the 6-pack at roughly 45–50 USD, i.e. 1,800–2,000 MRU, against a 1,500 MRU retail price. Enter the true cost before reordering; if it is above 1,500 MRU the line is sold at a loss'],
        ['10999', 'Organic coconut oil 1.66 L', '32 in stock (55 days), website price 500 MRU is below the 699 MRU cost while Loyverse sells at 800. Fix the website price, reorder on the next sailing'],
        ['10498', 'Equal 500 packets', '56 in stock (37 days), 10.7 a week, no cost. Part of the Equal wholesale flow; enter cost and reorder with the next Equal purchase'],
        ['10006', 'Dove Men antiperspirant', 'landed cost 254 above the 250 price. Funded 7 units only; reprice to 300 before they arrive'],
        ['10021 / 10019 / 10002', 'Dove body wash 905 ml', 'landed cost 426 above the 400 price. Reprice to 500 or drop'],
        ['10059', 'Colgate Optic White 360 toothbrush 8-pack', 'landed cost 825 above the 800 price; sells 0.7 a week. Reprice to 1,000 or drop'],
        ['10643', 'Friskies Gravy Pleasers 55 oz', 'cost 29 MRU vs price 5 MRU on a pack that costs about 25 USD: both numbers are wrong. Not funded'],
        ['10287 / 10045', "Hershey's zero sugar miniatures", 'landed margin 1 percent at 10 MRU per piece; 54 + 23 sold. Reprice to 15'],
        ['10580', 'Febreze Gain heavy duty', 'cost 500 vs price 150: cost entered per case. Not funded'],
        ['10123', 'Emergen-C', 'cost 888 vs price 500. Not funded'],
        ['197201 / 403396 / 396309', 'Vitamin E oil, charcoal toothbrush, Wizard odor eliminator', 'cost above price; 45 / 45 / 13 in stock. Correct the cost, then decide whether the price can hold'],
    ]))
    w("")

    # 17
    w("## 17. Category strategy\n")
    w("**Oral care is the store.** Toothpaste, mouthwash, toothbrushes and floss produced 173,318 MRU in the window, 29 percent of store revenue, from 75 SKUs, and the two Colgate tubes alone are 641 units. The category is where the customer already trusts the store, so it should be the first fully stocked shelf on the website: the four Crest Scope One sprays (Burlington, 400 MRU, 25 percent margin, 121 sold since May and all four at zero), Crest Outlast, Colgate Total, Colgate Baking Soda, Brush Buddies toothpaste, Grin Kiddo flossers, Swan rinses and the Dollar Tree toothbrushes. This purchase puts 1,337 USD, 59 percent of the existing-line budget, into that shelf. The pricing problem is also here: MaxFresh at 0 percent landed and Anticavity at 18 percent landed are the volume lines, and the freight on a 206 g tube is a larger share of cost than on a 400 MRU spray. Raise MaxFresh to 200 MRU (25 percent landed) and Anticavity to 150 MRU (34 percent); at those prices the two lines add roughly 13,500 MRU a month of gross profit at current volumes, nearly twice the monthly gross profit recorded by the entire Health & Pharmacy category (15,600 MRU over the 60-day window).\n")
    w("**Deodorants and body sprays are the fastest turning shelf after oral care and the emptiest.** 194 units from 13 lines, 44 percent availability, six selling lines at zero. The Dollar Tree lines (Arm & Hammer towelettes, Lady Speed Stick, Power Stick) sell at 37 percent margin on a 1.57 USD cost; the Sam's lines (Dove Men, Gillette, Degree, Secret) sell 1.5–3 a week at landed margins from below zero to 28 percent. Keep both tiers, but treat the Dollar Tree tier as the volume engine (Arm & Hammer and Lady Speed Stick at 7–8 a week; the Power Stick sprays at about 1) and reprice the Sam's tier to 300 MRU.\n")
    w("**Snacks and beverages are traffic, not margin.** 538 candy and snack units and 412 beverage units in the window at 10–50 MRU each; Sour Patch (231 units at 50 percent margin on a 0.12 USD cost) and Lulu plantain chips (86 units in six weeks from a new line) are the winners. SELETAR brings about 970 cans, pouches and bottles of soft drinks, most with no SKU yet; create them now, and read the beverage demand again in November before buying more. Do not buy more Fla-Vor-Ice (784 in stock) or Kool-Aid Jammers beyond the 32 funded.\n")
    w("**Health & Pharmacy is over-assorted and under-stocked where it matters.** 181 SKUs, 52 percent availability, 82 supplement SKUs of which 32 are in stock and 16 sold anything. The lines that sell are the Dollar Tree 100 MRU tier (antacid, melatonin, vitamin C, biotin, Advil 6-ct, Halls, Coralite) and the Amazon two-packs of Tylenol and Advil. The 1,000 MRU supplements sell one or two a month each. Stop adding supplement SKUs; fund the 100 MRU tier, which this purchase does.\n")
    w("**Hair care revenue is concentrated in two products.** Minoxidil (88,500 MRU) and the Dollar Tree ProSilk range (about 7,600 MRU from five SKUs at 63 MRU cost) are the hair care business. The Spanish Garden, Hair Chemist and Natural Wunderz salon lines (Burlington and Ross, 300–850 MRU cost) are about 70 percent of the dead-stock value in the category. Sell them down at a discount and do not repurchase.\n")
    w("**Home, baby, pet and electronics are service categories.** Keep the ten lines that turn (paper towels, bath tissue, gloves, Huggies wipes, hand towels, alcohol, peroxide, baking soda, hand sanitizer, air freshener), stop buying cables and chargers entirely until the 1,334 units in stock are below 300, and keep pet food off the list until the Friskies cost and price are corrected.\n")

    # 18
    w("## 18. Website recommendations\n")
    w(f"The site carries {len(P)} products in 9 categories and 41 subcategories, every one with a SKU, a price and a description, and its stock flags match Loyverse exactly. It generated three orders since May. The problems are availability and accuracy, not structure.\n")
    w("1. **Availability.** 430 products show \"Out of Stock\". Once SELETAR is received and the funded lines land on 19 October, 55 of those flip to in stock; that lifts availability from 54 to about 60 percent, and the next purchase should be sized to keep pushing the number up. Hide products that have not sold since May and are not being repurchased (section 16) instead of showing 193 permanently empty listings; a visitor who sees \"Out of Stock\" on half the catalogue does not come back.")
    w(f"2. **Prices.** {len(mismatch)} products show a different price online from the register. Correct the ten-fold keying errors first (Wise chips, Olay Rose Water bar, Delta Home soap, Power Flex, Nature Target collagen, Takis, Johnson's baby lotion, Ail Natural soap, Marine collagen), then align the rest. The coconut oil is listed below cost.")
    w(f"3. **Names.** Fix the typos listed in section 3 (\"63 oz\", \"whitennig\", \"Bilmol\", \"Sinkist\", \"Tootbruches\", \"trrth\", \"Shampooand\", \"CADITIONER\" on six Spanish Garden products, \"uggies\"). Search and Google indexing depend on the name. Use one naming pattern: brand, product, variant, size in metric and US units.")
    w(f"4. **Images.** {sum(1 for p in P if not p['images'])} products have no image; four have only a parent category. Every funded line should have a picture before it is put on sale.")
    w("5. **Duplicates.** Merge the twin listings (two Crest Scope 250 ml mouthwashes, two Colgate MaxFresh sizes shown as separate products with different names, four Firefly toothbrush SKUs, three omega-3 SKUs, two Power Flex listings) or name them so the difference is obvious.")
    w("6. **Missing products.** Seventeen Loyverse items are not on the site, including Dove Beauty Bar Original (48 in stock, marked not available for sale) and Children's Motrin (15 in stock). Publish the ones with stock.")
    w("7. **Categories.** The website taxonomy is good; push it back into Loyverse. Loyverse categories currently hold expiry months. Move the expiry month into the item description or a custom field and set the Loyverse category to the website subcategory, so that the register and the site report the same way.")
    w("8. **Selling online.** With three web orders in four months, the site's job is to bring the customer to WhatsApp and the store. Put the WhatsApp Business number and the store address on every product page, and show the 20 best sellers of section 11 on the home page once they are back in stock.\n")

    # 19
    w("## 19. Verification checklist and next steps\n")
    w("Before the purchase is placed:\n")
    w("1. Confirm the name, cut-off and ETA of the vessel after PITTSBURGH; the model assumes arrival about 19 October. If the PITTSBURGH warehouse can still take a few cartons, put the Colgate Anticavity (113 units, 254 USD) on it: it is the one line that will be empty before 19 October and cannot wait.")
    w("2. Walk the expiry list (`expiry-check-2026-09-07.md`, 107 lines). The two Colgate tags are confirmed stale; still pull and check the single-lot lines tagged 2025 (Snapple, Canada Dry, Scope Outlast mouthwash, Snickers Chunky, KitKat, Wrigley's, Benadryl) and correct the tags in Loyverse as lots are verified.")
    w("3. Confirm the AriZona flavours in the 5 Sam's cases on SELETAR; if none is Mucho Mango, add 35 Mucho Mango (about 27 USD) to the Sam's list.")
    w("4. Enter costs for minoxidil, Equal 500-ct, Dr Pepper, Alkaline water, Pepto Bismol, the Trident SKUs and the creatine; correct the per-case costs in section 3 item 6; correct the Secret cost to the Sam's price.")
    w("5. Create Loyverse SKUs for the SELETAR beverages (Pepsi, Poppi, Dr Pepper 35-pack, Goldfish, Dole, Takis, Skittles) and for the four new envelope lines (Crest + Scope, Optic White Stain Fighter, medium toothbrush multipack, odor eliminator) so nothing is received or sold as \"Article\".")
    w("6. Photograph the Burlington and Amazon lots on SELETAR against a list before they are unpacked, and receive them in Loyverse by purchase order.\n")
    w("After the purchase:\n")
    w("7. Reprice MaxFresh to 200 MRU, Anticavity to 150 MRU, Dove Men antiperspirant to 300 MRU, Dove body wash to 500 MRU, Hershey's miniatures to 15 MRU, and fix the 57 website price mismatches.")
    w("8. Retire the \"Article\" button on the register; require a search or scan.")
    w("9. Re-run `build_master.py`, `forecast.py` and `make_report.py` in the first week of October with receipts from 7 September, to size the purchase that lands about 16 November. The scripts take a read-only Loyverse token from the environment and write nothing to Loyverse or WooCommerce.\n")
    w("---\n")
    w(f"Generated {run.cfg['outputs']['report_generated_utc']} from {len(rec)} receipts, {len(M)} Loyverse items and {len(P)} website products. Model files: `data/americas-stores/forecast.csv` (all lines), `envelope.json` (priority list and pictures), `master.csv` (raw join).")
    return '\n'.join(L) + '\n'
