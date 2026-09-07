import json, math
from collections import defaultdict
items = json.load(open('model_out.json'))
BUDGET = 3000.0; NEW_ENV = 700.0
for i in items:
    i['fund_qty'] = 0; i['fund_usd'] = 0.0; i['remaining'] = i['need']
budget = BUDGET - NEW_ENV; spent = 0.0
# tiered allocation: four-week slices per line, in rank order, repeated until budget is exhausted
for tier in range(6):
    for i in items:
        if i['remaining'] <= 0 or i['cost_usd'] is None:
            continue
        slice_ = min(i['remaining'], max(math.ceil(i['rate'] * 28), 1))
        if i['supplier'] == 'DOLLAR TREE':
            slice_ = max(12, int(math.ceil(slice_ / 12) * 12))
        c = slice_ * i['cost_usd']
        if spent + c > budget:
            continue
        i['fund_qty'] += slice_
        i['fund_usd'] = round(i['fund_qty'] * i['cost_usd'], 2)
        i['remaining'] -= slice_
        spent += c
print('spent', round(spent, 2), 'lines funded', sum(1 for i in items if i['fund_qty']))
sup = defaultdict(lambda: [0, 0, 0.0])
for i in items:
    if i['fund_qty']:
        s = sup[i['supplier']]; s[0] += 1; s[1] += i['fund_qty']; s[2] += i['fund_usd']
for k, v in sorted(sup.items(), key=lambda x: -x[1][2]):
    print(k, v[0], 'lines', v[1], 'units', round(v[2], 2), 'USD')
json.dump(items, open('model_out2.json', 'w'), indent=1)
for n, i in enumerate(items, 1):
    if i['fund_qty']:
        print(f"{n:>3} {i['supplier'][:11]:11} {i['sku']:7} {i['item'][:44]:44} need {i['need']:>4} fund {i['fund_qty']:>4} ${i['fund_usd']:>7}")
