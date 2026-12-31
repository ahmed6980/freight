#!/usr/bin/env python3
"""storectl: one command line for the America's Stores purchasing pipeline.

  python3 data/americas-stores/storectl.py status [--brief]
  python3 data/americas-stores/storectl.py run --date YYYY-MM-DD [--only build,forecast] [--out DIR] [--set key=value ...]
  python3 data/americas-stores/storectl.py verify --date 2026-09-07

Exit codes: 0 ok, 1 error, 2 no Loyverse token, 3 token refused, 4 network/proxy blocked,
5 owner inputs incomplete (questions open), 6 reportlab missing (PDFs skipped).
Read-only towards Loyverse and WooCommerce: only GET requests are ever sent.
"""
from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import storelib as L  # noqa: E402

STAGES = ['build', 'forecast', 'report', 'pdfs']
MODEL_FILES = ['master.json', 'master.csv', 'envelope.json', 'forecast.json', 'forecast_summary.json', 'forecast.csv']


def out(msg=''):
    print(msg, flush=True)


# ----------------------------------------------------------------------------- run

def run_stages(run, only=None, quiet=False):
    import build_master
    import forecast as fc
    wanted = only or STAGES
    unknown = [s for s in wanted if s not in STAGES]
    if unknown:
        raise L.StoreError(f'unknown stage(s): {", ".join(unknown)}; known: {", ".join(STAGES)}')
    result = {}
    master = None
    if 'build' in wanted:
        master, diag = build_master.build(run)
        build_master.write(run, master)
        result['build'] = diag
        if not quiet:
            out(f"build: {diag['rows']} items -> {L.rel(run.model_path('master.json'))}")
    if 'forecast' in wanted:
        rows, envelope, summary = fc.forecast(run, master)
        fc.write(run, rows, envelope, summary)
        result['forecast'] = summary
        if not quiet:
            out('forecast: ' + fc.describe(rows, summary).replace('\n', '\n  '))
    if 'report' in wanted:
        gen = run.cfg.get('outputs', {}).get('report_generator', 'v2')
        if gen == 'legacy_2026_09_07':
            from legacy import make_report_2026_09_07 as legacy_report
            text = legacy_report.render(run)
        else:
            raise L.StoreError(f'report generator {gen!r} is not available', 1)
        path = run.doc_path('report', f'docs/americas-stores/purchasing-report-{run.date.isoformat()}.md')
        L.write_text(path, text)
        result['report'] = L.rel(path)
        if not quiet:
            out(f'report: {L.rel(path)}')
    if 'pdfs' in wanted:
        import make_order_pdfs
        try:
            written = make_order_pdfs.make_pdfs(run)
        except L.StoreError as e:
            if e.code != 6:
                raise
            result['pdfs_skipped'] = str(e)
            out(f'pdfs: SKIPPED - {e}')
        else:
            result['pdfs'] = [L.rel(p) for p, *_ in written]
            if not quiet:
                for p, n, units, total in written:
                    out(f'pdf: {L.rel(p)}  {n} lines, {units} units, {total:,.2f} USD')
                out(f"pdfs: {len(written)} suppliers, {sum(t for *_, t in written):,.2f} USD")
    return result


def cmd_run(a):
    overrides = dict(L.parse_override(s) for s in (a.set or []))
    run = L.load_run(a.date, out=a.out, overrides=overrides)
    if run.cfg.get('frozen') and not a.out and not a.force:
        raise L.StoreError(f'run {run.date} is frozen (its outputs are committed history); use --out DIR to rebuild elsewhere, or --force', 1)
    only = [s.strip() for s in a.only.split(',')] if a.only else None
    with L.RunLock():
        run_stages(run, only)
    return 0


# ----------------------------------------------------------------------------- verify

def cmd_verify(a):
    """Rebuild a frozen run in a temp folder and byte-compare with the committed outputs."""
    run_committed = L.load_run(a.date)
    tmp = Path(tempfile.mkdtemp(prefix='storectl-verify-'))
    try:
        run = L.load_run(a.date, out=tmp)
        with L.RunLock():
            run_stages(run, quiet=True)
        bad = 0
        for name in MODEL_FILES:
            ref, new = run_committed.model_path(name), tmp / name
            same = ref.is_file() and new.is_file() and filecmp.cmp(ref, new, shallow=False)
            bad += not same
            out(f"{'ok  ' if same else 'DIFF'} {L.rel(ref)}")
        rep_ref = run_committed.doc_path('report', '')
        rep_new = run.doc_path('report', '')
        same = rep_ref.is_file() and rep_new.is_file() and filecmp.cmp(rep_ref, rep_new, shallow=False)
        bad += not same
        out(f"{'ok  ' if same else 'DIFF'} {L.rel(rep_ref)}")
        bad += _verify_pdfs(run_committed, tmp)
        out('verify: all outputs identical' if not bad else f'verify: {bad} file(s) differ')
        return 0 if not bad else 1
    finally:
        if a.keep:
            out(f'kept {tmp}')
        else:
            shutil.rmtree(tmp, ignore_errors=True)


def _verify_pdfs(run_committed, tmp):
    """PDFs embed creation data, so compare their extracted text; needs pypdf, otherwise skipped."""
    try:
        from pypdf import PdfReader
    except ImportError:
        out('skip PDFs (pypdf not installed; text comparison not possible)')
        return 0
    bad = 0
    new_files = sorted((tmp / 'orders').glob('*.pdf')) if (tmp / 'orders').is_dir() else []
    ref_names = {p.name for p in run_committed.pdf_path('x').parent.glob(run_committed.cfg['outputs']['pdf_name'].replace('{slug}', '*'))}
    if {p.name for p in new_files} != ref_names:
        out(f'DIFF PDF set: committed {sorted(ref_names)} vs rebuilt {sorted(p.name for p in new_files)}')
        bad += 1
    for p in new_files:
        ref = run_committed.pdf_path('x').parent / p.name
        if not ref.is_file():
            continue
        txt = lambda f: ''.join(pg.extract_text() for pg in PdfReader(str(f)).pages)
        same = txt(ref) == txt(p)
        bad += not same
        out(f"{'ok  ' if same else 'DIFF'} {L.rel(ref)} (text)")
    return bad


# ----------------------------------------------------------------------------- status

def cmd_status(a):
    runs = L.list_runs()
    full = L.list_runs('full')
    lines = [f"runs: {len(runs)} ({', '.join(runs) or 'none'}); latest full run: {full[-1] if full else 'none'}"]
    try:
        import reportlab  # noqa: F401
        lines.append('PDFs: reportlab available')
    except ImportError:
        lines.append('PDFs: reportlab NOT installed (pip install reportlab)')
    out('\n'.join(lines))
    return 0


# ----------------------------------------------------------------------------- main

def parser():
    p = argparse.ArgumentParser(prog='storectl.py', description=__doc__.split('\n\n')[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('status', help='offline summary of runs and readiness')
    s.add_argument('--brief', action='store_true')
    s.set_defaults(fn=cmd_status)
    r = sub.add_parser('run', help='run pipeline stages for one date')
    r.add_argument('--date', required=True)
    r.add_argument('--only', help='comma-separated stages: ' + ','.join(STAGES))
    r.add_argument('--out', help='write outputs to this folder instead of the run paths')
    r.add_argument('--set', action='append', metavar='KEY=VALUE', help='override config (model.x=...) or inputs (inputs.x=...)')
    r.add_argument('--force', action='store_true', help='allow rewriting a frozen run in place')
    r.set_defaults(fn=cmd_run)
    v = sub.add_parser('verify', help='rebuild a frozen run in a temp folder and compare bytes')
    v.add_argument('--date', default='2026-09-07')
    v.add_argument('--keep', action='store_true')
    v.set_defaults(fn=cmd_verify)
    return p


def main(argv=None):
    a = parser().parse_args(argv)
    try:
        return a.fn(a)
    except L.StoreError as e:
        print(f'storectl: {e}', file=sys.stderr)
        return e.code


if __name__ == '__main__':
    sys.exit(main())
