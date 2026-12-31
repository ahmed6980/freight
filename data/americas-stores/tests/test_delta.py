"""Run-to-run delta, expiry list and owner-input validation."""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_delta as D  # noqa: E402
import make_expiry as X  # noqa: E402
import storectl  # noqa: E402
import storelib as L  # noqa: E402


def prod(i, sku, stock, price='100'):
    return dict(id=i, sku=sku, name=f'P{i}', is_in_stock=stock, prices=dict(price=price))


class WebDelta(unittest.TestCase):
    def test_16_september_matches_the_hand_written_analysis(self):
        md, data = D.delta(L.load_run('2026-09-16', need_receipts=False))
        w = data['web']
        self.assertEqual(w['products'], (929, 931))
        self.assertEqual(w['in_stock'], (499, 464))
        self.assertEqual((w['added'], w['removed'], w['went_out'], w['came_back'], w['added_without_stock']), (4, 2, 36, 2, 4))
        self.assertIn('Colgate Optic White Advanced Sparkling White', md)

    def test_synthetic(self):
        prev = [prod(1, 'a', True), prod(2, 'b', False), prod(3, 'c', True)]
        cur = [prod(1, 'a', False), prod(2, 'b', True, '120'), prod(4, 'd', False)]
        w = D.web_delta(cur, prev)
        self.assertEqual([p['id'] for p in w['added']], [4])
        self.assertEqual([p['id'] for p in w['removed']], [3])
        self.assertEqual([p['id'] for p in w['went_out']], [1])
        self.assertEqual([p['id'] for p in w['came_back']], [2])
        self.assertEqual(len(w['price']), 1)
        self.assertEqual([p['id'] for p in w['added_without_stock']], [4])


class StoreDelta(unittest.TestCase):
    def test_purchase_received_sku_reuse_and_forecast_check(self):
        def m(sku, name, stock, price=100, cost=50, sup='DOLLAR TREE', tag=''):
            return dict(sku=sku, name=name, in_stock=stock, price_mru=price, cost_mru=cost, supplier=sup, expiry_tag=tag)
        Mp = [m('1', 'Colgate Anticavity', 10), m('2', 'Excedrin 4 ct', 5), m('3', 'Snapple', 0, tag='2026/01')]
        Mc = [m('1', 'Colgate Anticavity', 200), m('2', 'Great Value decaf tea', 5), m('3', 'Snapple', 0, tag='2027/01'), m('4', 'New', 3)]
        Fp = [dict(sku='1', name='Colgate Anticavity', stock=10, fund_qty=100, priority='URGENT', u60=50, days_cover=5, wholesale=False),
              dict(sku='3', name='Snapple', stock=0, fund_qty=0, priority='OK', u60=4, days_cover=200, wholesale=False)]
        cur, prev = L.Run('2026-12-31', {}, {}), L.Run('2026-09-07', {}, {})
        cur._cache['receipts'] = [dict(receipt_date='2026-12-01T10:00:00Z', receipt_type='SALE', total_money=300,
                                       line_items=[dict(sku='1', quantity=3)]),
                                  dict(receipt_date='2026-09-01T10:00:00Z', receipt_type='SALE', total_money=999, line_items=[dict(sku='1', quantity=9)])]
        s = D.store_delta(cur, prev, Mc, Mp, Fp)
        self.assertEqual([c['sku'] for p, c in s['renamed']], ['2'])
        self.assertEqual(s['purchase']['rose'], 1)
        self.assertEqual(s['sales']['units'], 3)
        self.assertEqual(s['sales']['revenue_mru'], 300)
        self.assertEqual(s['forecast_check']['ok_out_now'], 1)
        self.assertEqual(len(s['expiry_tag']), 1)
        self.assertEqual([x['sku'] for x in s['added']], ['4'])


class Expiry(unittest.TestCase):
    def test_2026_09_07_totals_and_owner_verdicts(self):
        md, st = X.expiry(L.load_run('2026-09-07'))
        self.assertEqual((st['lines'], st['units'], st['cost_mru'], st['retail_mru']), (107, 8372, 404754, 734150))
        self.assertEqual(st['not_real'], 2)
        self.assertIn('tag not real', md)

    def test_verdict_lapses_when_tag_changes(self):
        run = L.Run('2026-12-31', {}, {'expiry_overrides': [dict(sku='1', tag='2026/08', verdict='not_real', confirmed_on='2026-09-07')]})
        run.derived = dict(expiry_cutoff=(2026, 12))
        F = [dict(sku='1', name='MaxFresh', expiry_tag='2026/11', stock=5, cost_mru=10, price_mru=20, u60=1, supplier='S', fund_qty=0)]
        md, st = X.expiry(run, F)
        self.assertEqual((st['lines'], st['not_real']), (1, 0))


class Validate(unittest.TestCase):
    def test_new_run_asks_the_interview_questions(self):
        run = L.Run('2026-12-31', {'kind': 'full'}, storectl.carry_forward(L.read_json(L.run_dir('2026-09-07') / 'owner-inputs.json'),
                                                                          dt.date(2026, 12, 31), '2026-09-07'))
        keys = [q['key'] for q in storectl.validate(run)]
        self.assertEqual(keys, ['this_purchase', 'next_purchase', 'budget_usd', 'safety_days', 'incoming', 'priority_list', 'previous_purchase'])

    def test_carry_forward_keeps_standing_rules_and_drops_the_purchase(self):
        prev = L.read_json(L.run_dir('2026-09-07') / 'owner-inputs.json')
        new = storectl.carry_forward(prev, dt.date(2026, 12, 31), '2026-09-07')
        for k in ('flagship', 'cost_override', 'expiry_overrides', 'wholesale', 'exclude', 'pack_sizes', 'supplier_notes'):
            self.assertEqual(new[k], prev[k], k)
        self.assertEqual(new['priority_list']['items'], [])
        self.assertEqual(new['incoming'], [])
        self.assertIsNone(new['budget_usd']['confirmed_on'])
        self.assertEqual(new['budget_usd']['value'], 4000)

    def test_answered_inputs_validate_clean(self):
        inp = storectl.carry_forward({}, dt.date(2026, 12, 31), None)
        inp.update(this_purchase=dict(vessel='X', eta='2027-02-01', confirmed_on='2026-12-31'), next_purchase=dict(eta='2027-03-01', confirmed_on='2026-12-31'),
                   budget_usd=dict(value=4000, confirmed_on='2026-12-31'), safety_days=dict(value=21, confirmed_on='2026-12-31'),
                   incoming_confirmed_on='2026-12-31', priority_list=dict(confirmed_on='2026-12-31', items=[]))
        self.assertEqual(storectl.validate(L.Run('2026-12-31', {'kind': 'full'}, inp)), [])


if __name__ == '__main__':
    unittest.main()
