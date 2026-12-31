"""Dates and horizons come from the run date and owner inputs, never from code."""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import storelib as L  # noqa: E402


class Derive(unittest.TestCase):
    def test_2026_09_07_matches_the_old_constants(self):
        d = L.load_run('2026-09-07').derived
        self.assertEqual(d['window_start'], dt.date(2026, 7, 9))
        self.assertEqual(d['window_days'], 61)
        self.assertEqual(d['f0'], dt.date(2026, 5, 4))
        self.assertEqual(d['full_days'], 127)
        self.assertEqual((d['h_arrive'], d['h_next'], d['h_cover']), (42, 70, 91))
        self.assertAlmostEqual(d['min_rate'], 6 / 91)
        self.assertEqual([k for _, k in d['months']], ['u_may', 'u_jun', 'u_jul', 'u_aug', 'u_sep'])
        self.assertEqual(d['pre_window_label'], 'May-Jun')

    def test_new_run_across_year_end(self):
        run = L.Run('2027-01-10', {'history_start': '2026-08-01', 'model': {'window_days': 61}},
                    {'this_purchase': {'eta': '2027-02-01'}, 'next_purchase': {'eta': '2027-03-01'}, 'safety_days': {'value': 14}})
        d = L.derive(run, need_receipts=False)
        self.assertEqual(d['window_start'], dt.date(2026, 11, 11))
        self.assertEqual((d['h_arrive'], d['h_next'], d['h_cover']), (22, 50, 64))
        self.assertEqual([k for _, k in d['months']], ['u_aug', 'u_sep', 'u_oct', 'u_nov', 'u_dec', 'u_jan'])
        self.assertEqual(d['expiry_cutoff'], (2027, 1))

    def test_missing_etas_leave_horizons_undefined(self):
        run = L.Run('2026-12-31', {'history_start': '2026-07-01'}, {})
        d = L.derive(run, need_receipts=False)
        self.assertNotIn('h_cover', d)

    def test_history_over_twelve_months_is_refused(self):
        run = L.Run('2027-09-01', {'history_start': '2026-08-01'}, {})
        with self.assertRaises(L.StoreError):
            L.derive(run, need_receipts=False)


class ExpiryTags(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(L.parse_expiry_tag('2026/09'), (2026, 9))
        self.assertEqual(L.parse_expiry_tag('2026/9'), (2026, 9))
        self.assertEqual(L.parse_expiry_tag('9/2029'), (2029, 9))
        self.assertEqual(L.parse_expiry_tag('11/25'), (2025, 11))
        for not_a_tag in ('COSMETICS', 'Health', '', None, '2026/13', '13/25', '2026-09'):
            self.assertIsNone(L.parse_expiry_tag(not_a_tag), not_a_tag)

    def test_fmt_day(self):
        self.assertEqual(L.fmt_day('2026-10-19'), '19 October 2026')
        self.assertEqual(L.fmt_day('2026-10-19', 'short'), '19 Oct')
        self.assertEqual(L.fmt_day('2026-10-05', 'medium'), '5 Oct 2026')

    def test_parse_override(self):
        self.assertEqual(L.parse_override('model.cover_rule=gap_aware'), ('model.cover_rule', 'gap_aware'))
        self.assertEqual(L.parse_override('inputs.budget_usd.value=5000'), ('inputs.budget_usd.value', 5000))


if __name__ == '__main__':
    unittest.main()
