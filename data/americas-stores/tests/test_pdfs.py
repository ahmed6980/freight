"""Supplier purchase lists for the 7 September run: seven providers, 3,999.46 USD."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_order_pdfs as P  # noqa: E402
import storelib as L  # noqa: E402


class SupplierLists(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lrun = L.load_run('2026-09-07')
        F = L.read_json(cls.lrun.model_path('forecast.json'))
        E = L.read_json(cls.lrun.model_path('envelope.json'))
        cls.lists = P.supplier_lists(cls.lrun, F, E)

    def test_totals(self):
        totals = {k: round(sum(r['line'] for r in rows), 2) for k, rows in self.lists}
        self.assertEqual(len(totals), 7)
        self.assertAlmostEqual(sum(totals.values()), 3999.46, places=2)
        self.assertAlmostEqual(totals['SAMS CLUB'], 2151.93, places=2)
        self.assertAlmostEqual(totals['DOLLAR TREE'], 1034.38, places=2)
        self.assertEqual([k for k, _ in self.lists][:2], ['SAMS CLUB', 'DOLLAR TREE'])

    def test_legacy_text_is_fixed(self):
        rows = dict(self.lists)['SAMS CLUB']
        t = P.texts(self.lrun, 'SAMS CLUB', rows)
        self.assertIn('226 Colgate Anticavity = 46 packs', t['guide'])
        self.assertTrue(t['conditions'].startswith('<b>Conditions:</b> Colgate MaxFresh'))

    def test_pack_guide_is_computed_for_new_runs(self):
        run = L.Run('2026-12-01', {'outputs': {}}, {'pack_sizes': {'10005': {'size': 5, 'unit': 'tubes', 'short': 'Colgate Anticavity'}}})
        g = P._pack_guide(run, [dict(sku='10005', qty=226, name='x', block='replenishment')])
        self.assertIn('226 Colgate Anticavity = 46 packs (230 tubes)', g)

    def test_slug(self):
        self.assertEqual(P.slug("SAMS CLUB"), 'sams-club')
        self.assertEqual(P.slug('AMAZON US'), 'amazon-us')


if __name__ == '__main__':
    unittest.main()
