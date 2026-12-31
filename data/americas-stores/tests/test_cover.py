"""Stock in transit is never stock on hand: urgency comes from the shelf, lot by lot."""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import storectl  # noqa: E402
import storelib as L  # noqa: E402


class Shelf(unittest.TestCase):
    def test_three_on_hand_forty_eight_on_the_water(self):
        lots = [(14, 48)]
        self.assertEqual(L.first_empty_day(3, 1.0, lots, 91), 3)
        self.assertEqual(L.shelf_gaps(3, 1.0, lots, 91), [(3, 14)])
        self.assertEqual(L.project(3, 1.0, lots, 10), 0)
        self.assertEqual(L.project(3, 1.0, lots, 20), 42)
        self.assertEqual(L.first_empty_day(3, 1.0, lots, 151), 3)   # the first empty day does not depend on the horizon

    def test_enough_on_hand_means_no_gap(self):
        self.assertIsNone(L.first_empty_day(30, 1.0, [(14, 48)], 60))
        self.assertEqual(L.shelf_gaps(30, 1.0, [(14, 48)], 60), [])

    def test_no_demand_never_empties(self):
        self.assertIsNone(L.first_empty_day(0, 0, [], 91))
        self.assertEqual(L.project(5, 0, [], 30), 5)

    def test_lot_after_horizon_is_ignored(self):
        self.assertEqual(L.first_empty_day(10, 1.0, [(100, 500)], 91), 10)
        self.assertEqual(L.shelf_gaps(10, 1.0, [(100, 500)], 91), [])

    def test_negative_stock_counts_as_empty(self):
        self.assertEqual(L.first_empty_day(-3, 1.0, [], 91), 0)


class Reclassification(unittest.TestCase):
    """On the 7 September data the gap-aware rule reclassifies exactly nine lines, all to URGENT:
    each was empty, or about to be, before the SELETAR lot landed on 21 September."""

    def test_nine_lines_change_and_all_become_urgent(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                code = storectl.main(['run', '--date', '2026-09-07', '--out', str(tmp), '--only', 'build,forecast', '--set', 'model.cover_rule=gap_aware'])
            self.assertEqual(code, 0)
            old = {x['sku']: x for x in L.read_json(L.HERE / 'forecast.json')}
            new = {x['sku']: x for x in L.read_json(tmp / 'forecast.json')}
            changed = {s: (old[s]['priority'], new[s]['priority']) for s in old if old[s]['priority'] != new[s]['priority']}
            self.assertEqual(set(changed), {'10685', '324586', '293033', '162631', '263907', '334222', '878616', '395517', '10240'})
            self.assertTrue(all(b == 'URGENT' for a, b in changed.values()), changed)
            self.assertTrue(all(new[s]['shelf_gap'] for s in changed))
            self.assertTrue(all(old[s]['need'] == new[s]['need'] for s in old), 'need formula must not change')
            crest = new['395517']
            self.assertEqual((crest['stock'], crest['incoming'], crest['days_cover']), (3, 48, 51))
            self.assertEqual(crest['days_cover_on_hand'], 3)
            self.assertTrue(crest['shelf_gap'].startswith('empty 1'))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_new_runs_default_to_gap_aware(self):
        import datetime as dt
        self.assertEqual(storectl.new_config(dt.date(2026, 12, 31), 'full', '2026-09-07')['model']['cover_rule'], 'gap_aware')


if __name__ == '__main__':
    unittest.main()
