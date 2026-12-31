"""The 7 September 2026 run must regenerate byte-for-byte from its config and owner inputs."""
import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import storectl  # noqa: E402


class LegacyRegression(unittest.TestCase):
    def test_verify_2026_09_07(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = storectl.main(['verify', '--date', '2026-09-07'])
        self.assertEqual(code, 0, buf.getvalue())
        self.assertIn('all outputs identical', buf.getvalue())

    def test_frozen_run_refuses_in_place_rewrite(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(storectl.main(['run', '--date', '2026-09-07']), 1)


if __name__ == '__main__':
    unittest.main()
