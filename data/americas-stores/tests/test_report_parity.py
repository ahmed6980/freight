"""The v2 report, run on the 7 September data with the legacy cover rule, agrees with the frozen report's tables."""
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_report  # noqa: E402
import storectl  # noqa: E402
import storelib as L  # noqa: E402


def section(md, num):
    m = re.search(rf'^## {num}\. .*?(?=^## {num + 1}\. |\Z)', md, re.S | re.M)
    return m.group(0) if m else ''


def table(text, first_col='#'):
    lines = [l for l in text.splitlines() if l.startswith('| ')]
    for i, l in enumerate(lines):
        cells = [c.strip() for c in l.strip('|').split('|')]
        if cells and cells[0] == first_col:
            head = cells
            rows = []
            for r in lines[i + 1:]:
                c = [x.strip() for x in r.strip('|').split('|')]
                if len(c) != len(head):
                    break
                rows.append(dict(zip(head, c)))
            return rows
    return []


class ReportParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        with contextlib.redirect_stdout(io.StringIO()):
            code = storectl.main(['run', '--date', '2026-09-07', '--out', str(cls.tmp), '--set', 'outputs.report_generator=v2',
                                  '--only', 'build,forecast,expiry,delta,facts,report'])
        assert code == 0
        cls.v2 = (cls.tmp / 'purchasing-report-2026-09-07.md').read_text(encoding='utf-8')
        cls.legacy = (L.ROOT / 'docs/americas-stores/purchasing-report-2026-09-07.md').read_text(encoding='utf-8')

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_top100_ranks_skus_and_quantities(self):
        old = [(r['#'], r['SKU'], r['Buy']) for r in table(section(self.legacy, 11))]
        new = [(r['#'], r['SKU'], r['Buy']) for r in table(section(self.v2, 11))]
        self.assertEqual(len(old), 100)
        self.assertEqual(old, new)

    def test_supplier_totals(self):
        # v2 headings carry the full supplier list (as the PDFs do): replenishment plus priority list and screenshots
        heads = sorted(float(x.replace(',', '')) for x in re.findall(r'^### .*?(\d[\d,]*\.\d\d) USD', section(self.v2, 13), re.M))
        self.assertEqual(heads, sorted([2151.93, 1034.38, 453.64, 220.47, 125.72, 9.96, 3.36]))
        self.assertAlmostEqual(sum(heads), 3999.46, places=2)
        # the frozen report headed each supplier with replenishment lines only; those match the v2 funded lines
        legacy = sorted(float(x.replace(',', '')) for x in re.findall(r'^### .*? lines, .*? units, (\d[\d,]*\.\d\d) USD', section(self.legacy, 13), re.M))
        F = L.read_json(self.tmp / 'forecast.json')
        by = {}
        for x in F:
            if x['fund_qty']:
                by[x['supplier'] or 'Unassigned'] = round(by.get(x['supplier'] or 'Unassigned', 0) + x['fund_usd'], 2)
        self.assertEqual(legacy, sorted(by.values()))

    def test_dead_stock_and_status(self):
        self.assertIn('193 lines with stock have not sold', self.v2)
        self.assertIn('**Status: PROVISIONAL.**', self.v2)
        self.assertIn('narrative not yet written', self.v2)

    def test_final_needs_every_slot_and_lint_catches_invented_figures(self):
        nd = self.tmp / 'narrative'
        nd.mkdir(exist_ok=True)
        for slot, _, _ in make_report.SLOTS:
            (nd / f'{slot}.md').write_text('Spend 2,889.76 USD on 69 lines.', encoding='utf-8')
        (nd / 'website.md').write_text('About 12,345 visitors a month saw out-of-stock tiles.', encoding='utf-8')
        run = L.load_run('2026-09-07', out=self.tmp, overrides={'outputs.report_generator': 'v2'})
        text, warnings = make_report.render(run)
        self.assertIn('**Status: FINAL.**', text)
        self.assertTrue(any('12,345' in w for w in warnings), warnings)
        self.assertFalse(any('2,889.76' in w for w in warnings), warnings)
        shutil.rmtree(nd)

    def test_short_names(self):
        self.assertEqual(make_report.short('Crest + Scope Whitening toothpaste (picture 2)', 40), 'Crest + Scope Whitening toothpaste')


if __name__ == '__main__':
    unittest.main()
