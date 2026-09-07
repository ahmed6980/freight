import csv, math, json
from collections import defaultdict

FX = 40.0            # MRU per USD (assumption, state in report)
DAYS_SINCE_SNAPSHOT = 77   # 22 Jun -> 7 Sep
H_ARRIVE_PITT = 28   # 7 Sep -> 5 Oct
H_COVER = 77         # cover through ~23 Nov (arrival of sailing after next + 21d safety)
BUDGET_USD = 3000.0
NEW_LINE_ENVELOPE = 700.0  # reserved for strategic new lines (assumption)

rows = list(csv.DictReader(open('june_top100.csv'), delimiter='|'))
inc = list(csv.DictReader(open('incoming_seletar.csv'), delimiter='|'))
incoming = defaultdict(int)
for r in inc:
    incoming[r['sku']] += int(r['units'])
# Dollar Tree SKU aliases (same product, different DT item codes over time)
alias = {'357953': '10607', '334222': '10660', '405360': '10666', '395517': None}

items = []
for r in rows:
    rate = int(r['sold93']) / 93.0
    onhand = int(r['onhand']); onorder = int(r['onorder'])
    proj_now = max(max(onhand, 0) + onorder - rate * DAYS_SINCE_SNAPSHOT, 0)
    sku = r['sku']
    inc_units = incoming.get(sku, 0)
    for a, target in alias.items():
        if target == sku:
            inc_units += incoming.get(a, 0)
    cost_mru = float(r['cost_mru']) if r['cost_mru'] else None
    cost_usd = round(cost_mru / FX, 2) if cost_mru else None
    stock_at_pitt = max(proj_now - rate * H_ARRIVE_PITT, 0) + inc_units
    need = math.ceil(max(rate * H_COVER - proj_now - inc_units, 0))
    days_cover = (proj_now + inc_units) / rate if rate else 999
    if proj_now + inc_units < rate * H_ARRIVE_PITT: pr = 'URGENT'
    elif proj_now + inc_units < rate * 56: pr = 'HIGH'
    elif need > 0: pr = 'MEDIUM'
    else: pr = 'OPPORTUNITY'
    items.append(dict(r, rate=rate, proj_now=round(proj_now), incoming=inc_units,
                      stock_at_pitt=round(stock_at_pitt), need=need, days_cover=round(days_cover),
                      cost_usd=cost_usd, priority=pr, weekly=round(rate*7, 1)))

# rank: urgency first (days cover), then velocity
order = {'URGENT': 0, 'HIGH': 1, 'MEDIUM': 2, 'OPPORTUNITY': 3}
items.sort(key=lambda x: (order[x['priority']], x['days_cover'], -x['rate']))

# budget allocation (greedy in rank order), skipping items without cost
budget = BUDGET_USD - NEW_LINE_ENVELOPE
spent = 0.0
for it in items:
    it['fund_qty'] = 0; it['fund_usd'] = 0.0
    if it['need'] <= 0 or it['cost_usd'] is None: continue
    line = it['need'] * it['cost_usd']
    if spent + line <= budget:
        it['fund_qty'] = it['need']; it['fund_usd'] = round(line, 2); spent += line
    else:
        q = int((budget - spent) // it['cost_usd'])
        if q > 0:
            it['fund_qty'] = q; it['fund_usd'] = round(q * it['cost_usd'], 2); spent += q * it['cost_usd']

json.dump(items, open('model_out.json', 'w'), indent=1)
print('spent on existing lines USD', round(spent, 2), 'of', budget)
print('counts', {p: sum(1 for i in items if i['priority'] == p) for p in order})
print('need>0', sum(1 for i in items if i['need'] > 0), 'funded>0', sum(1 for i in items if i['fund_qty'] > 0))
print('missing cost with need', [i['sku'] for i in items if i['need'] > 0 and i['cost_usd'] is None])
# supplier totals of funded
sup = defaultdict(lambda: [0, 0, 0.0])
for i in items:
    if i['fund_qty']:
        s = sup[i['supplier']]; s[0] += 1; s[1] += i['fund_qty']; s[2] += i['fund_usd']
for k, v in sup.items(): print(k, v)
