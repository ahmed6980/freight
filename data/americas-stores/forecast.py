#!/usr/bin/env python3
"""Demand forecast, need and budget allocation for the store purchase loading on the vessel after MAERSK PITTSBURGH (7 Sep 2026).
Inputs: master.json (Loyverse + WooCommerce join), incoming_seletar.csv. Outputs: forecast.json / forecast.csv / envelope.json."""
import json, csv, math, os, collections, datetime as dt
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(f'{D}/master.json'))
FX = 40.0                 # MRU per USD (assumption)
H_PITT = 42               # days until this purchase lands: the vessel after PITTSBURGH, ETA ~19 Oct (owner, 7 Sep)
H_NEXT = 70               # the purchase after this one lands ~16 Nov (4-week purchasing cadence)
H_COVER = 91              # cover through ~7 Dec: H_NEXT + 21 days safety stock (assumption; owner has not set a figure)
LANDED = 1.10             # freight + duty = 10 percent of goods value (owner, 7 Sep)
BUDGET = 4000.0
FULL_DAYS = 127           # 4 May - 7 Sep receipts available
F0 = dt.date(2026, 5, 4)
MIN_RATE = 6 / H_COVER    # fund an existing line only if it needs >= 6 units over the horizon (or is in the Top 100)

# incoming on MAERSK SELETAR (ETA 21 Sep), mapped to Loyverse SKUs
inc = collections.defaultdict(int)
for x in csv.DictReader(open(f'{D}/incoming_seletar.csv'), delimiter='|'):
    inc[x['sku']] += int(x['units'])
alias = {'SAMS-COKE': '10240', 'SAMS-SPRITE': '10062', 'SAMS-DP': '10208', 'SAMS-CAPRISUN': '10244', 'SAMS-FRISKIES': '10643'}
for a, t in alias.items(): inc[t] += inc.pop(a, 0)
inc['10685'] = 50                          # Wise variety: 1 box = 50 bags (sold per bag at 20 MRU)
ARIZONA_UNKNOWN = inc.pop('SAMS-AZ', 0)    # 5 cases (120 bottles), flavour unknown: not netted per SKU
EXCLUDE = {'10224'}                        # generic "Article" line
WHOLESALE = {'10026', '10130', '10246', '10122', '10041', '10103'}   # Equal 1000, Splenda 1000/500, water, paper towels: bulk lines outside the store budget
COST_OVERRIDE = {'10140': 135}             # Secret: Loyverse cost 43.5 MRU is implausible; June export had 135 MRU (3.38 USD)
HOLD = {'10071': f'{ARIZONA_UNKNOWN} AriZona bottles on SELETAR, flavour unknown', '10007': f'{ARIZONA_UNKNOWN} AriZona bottles on SELETAR, flavour unknown', '10243': f'{ARIZONA_UNKNOWN} AriZona bottles on SELETAR, flavour unknown'}

rows = []
for r in R:
    if r['sku'] in EXCLUDE: continue
    stock = r['in_stock'] or 0
    u60, uall = r['u60'], r['uall']
    rate_raw = u60 / 61
    if stock <= 0 and u60 > 0:
        rate = min(u60 / r['active_days'], rate_raw * 1.5); basis = f"{u60} in {r['active_days']} active days (sold out {r['last_sale'][5:]})"
    elif stock <= 0 and uall > 0 and r['last_sale']:
        first = max(dt.date.fromisoformat(r['first_sale']), F0); last = dt.date.fromisoformat(r['last_sale'])
        act = max((last - first).days + 1, 30)
        rate = min(uall / act, (uall / FULL_DAYS) * 1.5); basis = f"{uall} May-Jun, sold out {r['last_sale'][5:]}"
    else:
        rate = rate_raw; basis = f"{u60} in 61 days"
    incoming = inc.get(r['sku'], 0); cover = stock + incoming
    need = max(math.ceil(rate * H_COVER - cover), 0) if rate > 0 else 0
    days_cover = round(cover / rate) if rate > 0 else (9999 if cover > 0 else 0)
    if rate == 0: pr = 'NONE'
    elif cover < rate * H_PITT: pr = 'URGENT'
    elif cover < rate * H_NEXT: pr = 'HIGH'
    elif need > 0: pr = 'MEDIUM'
    else: pr = 'OK'
    cost_mru = COST_OVERRIDE.get(r['sku'], r['cost_mru'])
    cost_usd = round(cost_mru / FX, 2) if cost_mru else None
    price = r['woo_price'] if r['woo_price'] != '' else r['price_mru']     # website price is what the customer sees
    margin = (price - cost_mru * LANDED) / price if price and cost_mru else None      # landed margin
    gross = (price - cost_mru) / price if price and cost_mru else None
    rows.append(dict(r, stock=stock, rate=round(rate, 4), rate_basis=basis, weekly=round(rate * 7, 1), incoming=incoming, need=need, days_cover=days_cover,
                     priority=pr, cost_mru_used=cost_mru, cost_usd=cost_usd, landed_usd=round(cost_usd * LANDED, 2) if cost_usd else None, sell_price=price, margin=round(margin, 3) if margin is not None else None, gross_margin=round(gross, 3) if gross is not None else None,
                     wholesale=r['sku'] in WHOLESALE, fund_qty=0, fund_usd=0.0, note=''))

store = [x for x in rows if not x['wholesale']]
top100 = sorted(store, key=lambda x: (-x['u60'], -x['r60']))[:100]
for n, x in enumerate(top100, 1): x['rank60'] = n

# ---- envelope for the owner priority list and picture products (new or history-less lines) ----
S = {x['sku']: x for x in rows}
def est(sku, qty, usd_each=None, src='Loyverse cost', note=''):
    x = S.get(sku)
    c = usd_each if usd_each is not None else (x['cost_usd'] if x else None)
    return dict(sku=sku or '(new)', name=x['name'] if x else '', stock=x['stock'] if x else None, u60=x['u60'] if x else None, uall=x['uall'] if x else None,
                qty=qty, usd_each=c, usd=round(qty * c, 2) if c else 0.0, cost_source=src, note=note)
PRIORITY = [
    ('Quaker Old Fashioned Oats 10 lb', est('10046', 4, note='0 stock, no sales since May because never in stock; 600 MRU retail')),
    ('Secret Invisible Powder Fresh', est('10140', 0, note='funded in the main list (see Top 100); cost corrected to 135 MRU')),
    ('Crest Pro-Health Advanced', est('10380', 12, note='0 stock, no sales since May (never in stock)')),
    ('Crest + Scope Whitening toothpaste (picture 2)', est(None, 10, 3.40, 'estimate: Sam\'s 5-pack ~17 USD', 'new line; create SKU before receipt')),
    ('Excedrin Extra Strength', est('392408', 12, note='Dollar Tree 4-ct; 3 sold since May, stock 0 since 16 May')),
    ('Colgate Total Whitening 6 oz', est('10336', 0, note='funded in the main list (9)')),
    ('Head & Shoulders 2-in-1', est('10053', 3, note='1 sold since May; 3 units of 10054 Scalp Restore still in stock')),
    ('Crest 3D White (picture 1)', est('10044', 12, note='2 sold since May, stock 0 since 6 Jul')),
    ('Magnesium glycinate', est('10133', 2, note='0 sales; SKU 10099 carries a 9,894 MRU cost error')),
    ('Tums (bottle)', est(None, 2, 14.00, 'estimate: Sam\'s Tums Ultra 3x160 ct', 'only the Dollar Tree 2-ct chewy bites exist in Loyverse (10487)')),
    ('Creatine', est('10493', 1, 25.00, 'estimate: Member\'s Mark creatine 1 kg', 'no cost/price in Loyverse; 2,000+ MRU price point sells slowly (Orgain 1 sold)')),
    ("One A Day Women's", est('10293', 2, note="0 sales; Men's (10174) sold 7 in Aug and is funded")),
    ('Medium toothbrush (multi-pack)', est(None, 6, 6.00, 'estimate: Colgate Extra Clean 6-pack', 'new line; sell singles at 50 MRU')),
    ('TRESemmé', est('10003', 2, note='0 sales since May')),
    ('Zinc', est(None, 12, 1.57, 'estimate: Dollar Tree People\'s Choice zinc', 'Member\'s Mark C+zinc (10517) at 21 USD is too dear for the 100 MRU shelf')),
    ('Dove shampoo', est('10143', 2, note='0 sales since May')),
    ('Whey protein', est(None, 1, 30.00, 'estimate: 2 lb tub', 'no history; test with one unit')),
    ('Vitamin D', est('10518', 2, note='owner priority; note 21 Nature Made D3 (843231) and 10 People\'s Choice D3 in stock with 1 sale since May')),
    ('Cheez-It / Goldfish', est('10348', 36, 0.40, 'estimate: Sam\'s 45-ct variety', 'Goldfish 36 ct already on SELETAR')),
    ('Trident', est(None, 28, 0.86, 'estimate: Sam\'s 14-pack ~12 USD', '7 Trident SKUs exist with no cost and 0 stock')),
    ('Toilet odor eliminator', est(None, 2, 15.00, 'estimate: Poo-Pourri 2-pack', 'new line')),
    ('Vaseline 250 ml', est(None, 6, 3.50, 'estimate: Sam\'s/Walmart 250 ml', 'owner priority; new size, create SKU; 191 small jars (10178/10179) in stock, 0 sold in 60 days')),
    ('Perfume', est(None, 1, 25.00, 'estimate (Burlington/Ross)', 'new category with no data; one unit to test, choose a known brand')),
    ('Dymatize Super Mass Gainer', est(None, 1, 45.00, 'estimate: 6 lb', 'no history; one unit')),
]
PICTURES = [
    (1, 'Crest 3D White 3.3 oz', '10044', 'priority list: 12 funded from the envelope'),
    (2, 'Crest + Scope Whitening', None, 'priority list: 10 funded from the envelope (new SKU)'),
    (3, 'Colgate Optic White Stain Fighter 4.8 oz', None, 'new line: 10 funded from the envelope (est. 3.50 USD)'),
    (4, "Member's Mark Omega-3 900 mg + D3, 200 ct (900 MRU)", '10131', '1 in stock; 0 sold since May across three omega-3 SKUs: 1 unit only'),
    (5, 'Colgate Sparkling White Baking Soda 8 oz', '10500', '0 sales of the 8 oz; buy the Dollar Tree 5 oz (240096) instead: 24 funded in main list'),
    (6, 'Colgate Total Whitening 6 oz 5-pack', '10336', 'main list'),
    (7, 'April Bath natural sponges (100 MRU)', '207665', 'main list'),
    (8, 'AriZona Fruit Punch (50 MRU)', '10071', 'on hold: 120 AriZona bottles on SELETAR, flavour unknown'),
    (9, 'AriZona Mucho Mango (50 MRU)', '10007', 'on hold: as above'),
    (10, 'Coca-Cola 355 ml (40 MRU)', '10240', '175 cans on SELETAR; do not buy'),
    (11, 'Brush Buddies floss picks 80 ct (100 MRU)', '10589', 'new in Loyverse, 0 sales: 12 from the envelope'),
    (12, 'Bebe 2-pc tongue scrapers (300 MRU)', '10491', 'no cost, 0 sales: 12 from the envelope (est. 1.57 USD)'),
    (13, 'Crest Complete Scope Outlast Ultra 6.3 oz (150 MRU)', '10157', 'main list'),
    (14, "Member's Mark bath towels (200 MRU)", '10029', 'main list'),
    (15, 'Colgate Zig Zag toothbrush (100 MRU)', '10463', 'no cost, 0 sales; generic "Colgate toothbrush" 10189 sold 12 since May: 12 from the envelope (est. 1.25 USD)'),
    (16, 'Degree Men Cool Rush 2.7 oz (200 MRU)', '10158', 'main list'),
]
PIC_EXTRA = [est(None, 10, 3.50, 'estimate', 'Colgate Optic White Stain Fighter (picture 3)'),
             est('10131', 1, note='Omega-3 + D3 200 ct (picture 4)'),
             est('10589', 12, src='Loyverse cost (Dollar Tree item)', note='Brush Buddies floss picks (picture 11)'),
             est('10491', 12, 1.57, 'estimate: Dollar Tree', 'Bebe tongue scrapers (picture 12)'),
             est('10463', 12, 1.25, 'estimate', 'Colgate Zig Zag toothbrush (picture 15)')]
# second set of 16 screenshots received on 7 September (website listings marked with red crosses; the owner states every one is urgent and the marks carry no meaning)
PICTURES_B = [
    (1, 'Head & Shoulders Anti-Dandruff Shampoo Scalp Restore 1.15 L (800 MRU); partial "CONDITIONER 1,500 MRU" above it', '10054', 'matched by name and size', '3 in stock, 0 sold since May: 3 from the envelope. The conditioner at 1,500 MRU is cut off: SCREENSHOT PRODUCT — MATCH NOT CONFIRMED'),
    (2, 'Pantene Pro-V Ultimate Care 3-in-1 Shampoo 1.13 L (600 MRU)', '10056', 'matched by name and size', '7 in stock, 3 sold in 60 days (about 5 months of cover): not funded'),
    (3, 'Shea Moisture Coconut & Hibiscus Curl Defining Trio (1,800 MRU)', '10129', 'matched by name; Loyverse price 1,550 vs website 1,800; Loyverse cost 130 MRU is a keying error', '1 in stock, 1 sold since May: 2 from the envelope at an estimated 25 USD'),
    (4, 'Shea Moisture Coconut & Hibiscus Curl Enhancing Smoothie 20 oz (1,000 MRU)', '10256', 'matched by name and price; duplicate of 10127 (600 g, cost 799)', '7 in stock, 0 sold since May: not funded; merge 10256 and 10127'),
    (5, 'Colgate Sparkling White Baking Soda Mint Zing 8 oz / 226 g', '10500', 'matched by name and size', '0 in stock, 0 sales ever recorded: 12 from the envelope (5.75 USD)'),
    (6, 'Colgate Sparkling White (same image repeated)', '10500', 'duplicate of image 5', 'as image 5'),
    (7, 'Colgate Total Whitening 5-pack', '10336', 'matched by name', 'main list: 9 funded'),
    (8, 'Colgate Optic White Stain Fighter gel', None, 'SCREENSHOT PRODUCT — MATCH NOT CONFIRMED (no Loyverse SKU; 10335 "Optic White Platinum" is a different product)', 'new line: 10 from the envelope (est. 3.50 USD)'),
    (9, 'Crest + Scope Whitening, Minty Fresh Striped', None, 'SCREENSHOT PRODUCT — MATCH NOT CONFIRMED (no Loyverse SKU)', 'new line: 10 from the envelope (est. 3.40 USD); on the priority list'),
    (10, 'Crest 3D White 93 g', '10044', 'matched by name', 'priority list: 12 from the envelope'),
    (11, 'Vehicle management screen: 2016 Toyota RAV4, VIN JTMRJREVXGD025715, lot 61744836, Savannah GA, Afimex Logistics', None, 'not a store product', 'Afimex Logistics vehicle record; excluded from the purchasing analysis'),
    (12, 'Dove Men+Care 2-in-1 Shampoo & Conditioner Fresh Clean 1.18 L (600 MRU)', '10058', 'matched by name and size', '0 in stock, 1 sold since May, landed margin below zero at 600: 3 from the envelope; reprice to 750'),
    (13, 'Dove Body Wash Refresh, cucumber & green tea (400 MRU)', '10534', 'matched by name; duplicate of 10019 "Dove Body Wash Refreshing 905 ml"', '0 in stock, 7 percent landed margin: 4 from the envelope; merge with 10019 and reprice to 500'),
    (14, "Member's Mark Disinfecting Wipes 4 × 312 (600 MRU)", None, 'SCREENSHOT PRODUCT — MATCH NOT CONFIRMED (Loyverse has single 78-ct canisters 10076/10077/10031 at 200 MRU; no 4-pack SKU)', '2 packs from the envelope (est. 16 USD each). At 600 MRU the 4-pack sells below its 700 MRU landed cost: sell as four singles at 250 or reprice to 900'),
    (15, 'Degree Men Dry Protection Cool Rush 2.7 oz (200 MRU)', '10158', 'matched by name and size', 'main list: 9 funded'),
    (16, 'Crest Scope One 4-pack Peppermint breath mist (400 MRU) and Crest Pro-Health One 3-pack Clean Mint (400 MRU)', '10595', 'both matched by name (10595, 10715)', 'Scope One Peppermint: 7 funded in the main list. Pro-Health One 10715: 0 in stock, 11 sold since May: 4 from the envelope'),
]
PIC_EXTRA_B = [est('10054', 3, note='Head & Shoulders Scalp Restore 1.15 L (set B image 1)'),
               est('10129', 2, 25.00, 'estimate: Sam\'s Club trio', 'Shea Moisture Curl Defining Trio (set B image 3); Loyverse cost 130 is wrong'),
               est('10500', 12, note='Colgate Sparkling White 8 oz (set B images 5-6)'),
               est('10058', 3, note='Dove Men+Care 2-in-1 1.18 L (set B image 12)'),
               est('10534', 4, note='Dove Body Wash Refresh (set B image 13)'),
               est(None, 2, 16.00, 'estimate: Sam\'s Club 4 x 312', "Member's Mark Disinfecting Wipes 4-pack (set B image 14)"),
               est('10715', 4, note='Crest Pro-Health One 3-pack (set B image 16)')]
env_priority = round(sum(e['usd'] for _, e in PRIORITY), 2); env_pictures = round(sum(e['usd'] for e in PIC_EXTRA + PIC_EXTRA_B), 2)
NEW_ENV = env_priority + env_pictures
json.dump(dict(priority=[dict(label=l, **e) for l, e in PRIORITY], pictures=PICTURES, pictures_b=PICTURES_B, picture_extra=PIC_EXTRA + PIC_EXTRA_B, picture_extra_a=PIC_EXTRA, picture_extra_b=PIC_EXTRA_B, env_priority=env_priority, env_pictures=env_pictures, env_total=NEW_ENV),
          open(f'{D}/envelope.json', 'w'), indent=1, ensure_ascii=False)

# ---- budget allocation across existing lines ----
order = {'URGENT': 0, 'HIGH': 1, 'MEDIUM': 2, 'OK': 3, 'NONE': 4}
for x in store:
    notes = []
    if x['need'] > 0 and not x['cost_usd']: notes.append('no cost in Loyverse: cannot budget')
    if x['sku'] in HOLD: notes.append(HOLD[x['sku']])
    if x['margin'] is not None and x['margin'] < 0: notes.append(f'landed cost {x["cost_mru_used"]*LANDED:.0f} > price {x["sell_price"]:.0f} MRU: fix cost/price before reorder')
    elif x['margin'] is not None and x['margin'] < 0.15: notes.append(f'landed margin {x["margin"]*100:.0f}%: reprice')
    if x['need'] > 0 and x['cost_usd'] and x['rate'] < MIN_RATE and 'rank60' not in x: notes.append(f'slow line (<6 units per {H_COVER} d): not funded')
    x['note'] = '; '.join(notes)
cand = [x for x in store if x['need'] > 0 and x['cost_usd'] and x['sku'] not in HOLD and (x['margin'] is None or x['margin'] >= 0) and (x['rate'] >= MIN_RATE or 'rank60' in x)]
FLAGSHIP = {'10043'}   # number-one unit seller: funded first, one 14-day slice, conditional on repricing to 200 MRU
cand.sort(key=lambda x: (0 if x['sku'] in FLAGSHIP else 1, order[x['priority']], -x['r60']))
for x in cand:
    if x['sku'] in FLAGSHIP: x['note'] = 'sold at cost at 150 MRU; buy ONLY if repriced to 200 MRU before ordering'
budget = round(BUDGET - NEW_ENV, 2); spent = 0.0
for x in cand: x['remaining'] = x['need']
for tier in range(8):
    for x in cand:
        if x['remaining'] <= 0: continue
        thin = x['margin'] is not None and x['margin'] < 0.15
        if thin and tier > 0: continue                                   # thin-margin lines: one 14-day slice, then reprice
        sl = min(x['remaining'], max(math.ceil(x['rate'] * (14 if thin else 28)), 1))
        if x['supplier'] == 'DOLLAR TREE': sl = min(max(12, int(math.ceil(sl / 12) * 12)), max(x['remaining'], 12))
        c = sl * x['cost_usd']
        if spent + c > budget: continue
        x['fund_qty'] += sl; x['fund_usd'] = round(x['fund_qty'] * x['cost_usd'], 2); x['remaining'] -= sl; spent += c
summary = dict(h_arrive=H_PITT, h_next=H_NEXT, h_cover=H_COVER, landed=LANDED, budget=BUDGET, envelope=NEW_ENV, env_priority=env_priority, env_pictures=env_pictures, existing_budget=budget, existing_spent=round(spent, 2),
               lines=sum(1 for x in cand if x['fund_qty']), units=sum(x['fund_qty'] for x in cand), total=round(spent + NEW_ENV, 2), unallocated=round(BUDGET - spent - NEW_ENV, 2))
json.dump(rows, open(f'{D}/forecast.json', 'w'), indent=1, ensure_ascii=False)
json.dump(summary, open(f'{D}/forecast_summary.json', 'w'), indent=1)
keys = ['rank60', 'sku', 'name', 'supplier', 'woo_parent', 'woo_sub', 'stock', 'incoming', 'u60', 'uall', 'rate_basis', 'weekly', 'days_cover', 'need', 'priority', 'cost_mru_used', 'cost_usd', 'landed_usd', 'sell_price', 'gross_margin', 'margin', 'fund_qty', 'fund_usd', 'note', 'expiry_tag', 'last_sale']
with open(f'{D}/forecast.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=keys, delimiter='|', extrasaction='ignore'); w.writeheader()
    for x in sorted(rows, key=lambda x: (x.get('rank60', 999), -x['u60'])): w.writerow({k: x.get(k, '') for k in keys})
print(summary)
print('need>0 store lines', sum(1 for x in store if x['need'] > 0), 'cost of all needs USD', round(sum(x['need'] * x['cost_usd'] for x in store if x['need'] > 0 and x['cost_usd']), 2))
print('priority (lines with any sales)', collections.Counter(x['priority'] for x in store if x['u60'] > 0 or x['uall'] > 0))
print('top100 priority', collections.Counter(x['priority'] for x in top100))
sup = collections.defaultdict(lambda: [0, 0, 0.0])
for x in cand:
    if x['fund_qty']: s = sup[x['supplier'] or 'Unassigned']; s[0] += 1; s[1] += x['fund_qty']; s[2] += x['fund_usd']
for k, v in sorted(sup.items(), key=lambda kv: -kv[1][2]): print(f'{k:14} {v[0]:>3} lines {v[1]:>5} units {v[2]:>8.2f} USD')
print()
for x in sorted(cand, key=lambda x: -x['fund_usd']):
    if x['fund_qty']:
        print(f"{x['priority']:6} {x.get('rank60','-'):>3} {x['sku']:7} {x['name'][:42]:42} {x['supplier'][:8]:8} stk {x['stock']:>4} inc {x['incoming']:>3} wk {x['weekly']:>5} cov {x['days_cover']:>4} need {x['need']:>4} fund {x['fund_qty']:>4} ${x['fund_usd']:>7.2f} m{(x['margin'] or 0)*100:>3.0f}% {x['note'][:40]}")
print('\nURGENT/HIGH not funded:')
for x in store:
    if x['priority'] in ('URGENT','HIGH') and not x['fund_qty'] and (x['u60']>=5 or 'rank60' in x): print(f"  {x.get('rank60','-'):>3} {x['sku']:7} {x['name'][:42]:42} stk {x['stock']:>4} inc {x['incoming']:>3} wk {x['weekly']:>5} need {x['need']:>4} cost {x['cost_usd']} {x['note'][:70]}")
