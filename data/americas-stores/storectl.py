#!/usr/bin/env python3
"""storectl: one command line for the America's Stores purchasing pipeline.

  storectl.py status [--brief]                     offline: runs, data age, token, PDFs, git, open questions
  storectl.py init --date D [--kind full|web]      start a run; carries standing rules forward from the last run
  storectl.py validate --date D [--json]           owner inputs that are missing or stale, as questions (exit 5)
  storectl.py fetch --date D [--source ...]        read-only pull of WooCommerce and Loyverse into dated folders
  storectl.py run --date D [--only stages]         build, forecast, expiry, delta, facts, report, pdfs
  storectl.py verify --date 2026-09-07             rebuild a frozen run in a temp folder and compare
  storectl.py check-secrets [paths]                refuse token-like values in the staged diff or in paths

Exit codes: 0 ok, 1 error, 2 no Loyverse token, 3 token refused, 4 network/proxy blocked,
5 owner inputs incomplete (questions open), 6 reportlab missing (PDFs skipped).
Read-only towards Loyverse and WooCommerce: only GET requests are ever sent.
"""
from __future__ import annotations

import argparse
import datetime as dt
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import storelib as L  # noqa: E402

STAGES = ['build', 'forecast', 'expiry', 'delta', 'facts', 'report', 'pdfs']
WEB_STAGES = ['delta']
LEGACY_STAGES = ['build', 'forecast', 'report', 'pdfs']
MODEL_FILES = ['master.json', 'master.csv', 'envelope.json', 'forecast.json', 'forecast_summary.json', 'forecast.csv']
CARRY = ['landed_factor', 'fx_mru_per_usd', 'min_units_over_horizon', 'funding', 'exclude', 'exclude_notes', 'wholesale', 'wholesale_note',
         'cost_override', 'flagship', 'expiry_overrides', 'pack_sizes', 'rename', 'supplier_notes']


def out(msg=''):
    print(msg, flush=True)


def plural(n, word, many=None):
    return f'{n} {word if n == 1 else (many or word + "s")}'


def dump_json(path, obj):
    """Hand-edited run files: indented, UTF-8, trailing newline."""
    L.write_text(path, json.dumps(obj, indent=1, ensure_ascii=False) + '\n')


# ----------------------------------------------------------------------------- run

def run_stages(run, only=None, quiet=False):
    import build_master
    import forecast as fc
    kind = run.cfg.get('kind', 'full')
    wanted = only or (WEB_STAGES if kind == 'web' else STAGES)
    unknown = [s for s in wanted if s not in STAGES]
    if unknown:
        raise L.StoreError(f'unknown stage(s): {", ".join(unknown)}; known: {", ".join(STAGES)}')
    if kind == 'web' and set(wanted) - set(WEB_STAGES):
        raise L.StoreError('this is a web-only run (no Loyverse data for its date): only the delta stage applies', 1)
    say = (lambda m: None) if quiet else out
    result = {}
    master = rows = envelope = summary = None
    if 'build' in wanted:
        master, diag = build_master.build(run)
        build_master.write(run, master)
        result['build'] = diag
        say(f"build: {diag['rows']} items -> {L.rel(run.model_path('master.json'))}")
    if 'forecast' in wanted:
        rows, envelope, summary = fc.forecast(run, master)
        fc.write(run, rows, envelope, summary)
        result['forecast'] = summary
        say('forecast: ' + fc.describe(rows, summary).replace('\n', '\n  '))
    if 'expiry' in wanted:
        import make_expiry
        md, stats = make_expiry.expiry(run, rows)
        path = run.doc_path('expiry', f'docs/americas-stores/expiry-check-{run.date.isoformat()}.md')
        L.write_text(path, md)
        result['expiry'] = stats
        say(f"expiry: {stats['lines']} in-stock lines tagged {stats['cutoff']} or earlier ({stats['units']:,} units, "
            f"{stats['cost_mru']:,} MRU at cost), {stats['soon_lines']} more within 3 months -> {L.rel(path)}")
    if 'delta' in wanted:
        import make_delta
        md, data = make_delta.delta(run, master)
        path = run.doc_path('delta', f'docs/americas-stores/refresh-{run.date.isoformat()}.md')
        L.write_text(path, md)
        L.write_json(run.model_path('delta.json'), data, indent=1)
        result['delta'] = data
        w = data.get('web')
        say(f"delta: vs {data.get('previous_run') or 'nothing'}" + (f"; website {w['in_stock'][0]} -> {w['in_stock'][1]} in stock" if w else '') + f' -> {L.rel(path)}')
    if 'facts' in wanted:
        import make_expiry
        import make_facts
        F = rows if rows is not None else L.read_json(run.model_path('forecast.json'))
        E = envelope if envelope is not None else L.read_json(run.model_path('envelope.json'))
        SM = summary if summary is not None else L.read_json(run.model_path('forecast_summary.json'))
        ex = result.get('expiry') or make_expiry.expiry(run, F)[1]
        dp = run.model_path('delta.json')
        de = result.get('delta') or (L.read_json(dp) if dp.is_file() else None)
        facts = make_facts.facts(run, F, E, SM, master, ex, de, validate(run))
        L.write_json(run.model_path('facts.json'), facts, indent=1)
        result['facts'] = L.rel(run.model_path('facts.json'))
        say(f"facts: {L.rel(run.model_path('facts.json'))} ({len(facts['open_questions'])} open questions)")
    if 'report' in wanted:
        gen = run.cfg.get('outputs', {}).get('report_generator', 'v2')
        if gen == 'legacy_2026_09_07':
            from legacy import make_report_2026_09_07 as legacy_report
            text, lint = legacy_report.render(run), []
        else:
            try:
                import make_report
            except ImportError:
                raise L.StoreError('the v2 report generator (make_report.py) is not installed', 1)
            text, lint = make_report.render(run)
        path = run.doc_path('report', f'docs/americas-stores/purchasing-report-{run.date.isoformat()}.md')
        L.write_text(path, text)
        result['report'] = L.rel(path)
        result['lint'] = lint
        say(f'report: {L.rel(path)}')
        for w in lint:
            say(f'  lint: {w}')
    if 'pdfs' in wanted:
        import make_order_pdfs
        try:
            written = make_order_pdfs.make_pdfs(run, rows, envelope)
        except L.StoreError as e:
            if e.code != 6:
                raise
            result['pdfs_skipped'] = str(e)
            out(f'pdfs: SKIPPED - {e}')
        else:
            result['pdfs'] = [L.rel(p) for p, *_ in written]
            for p, n, units, total in written:
                say(f'pdf: {L.rel(p)}  {n} lines, {units} units, {total:,.2f} USD')
            say(f"pdfs: {len(written)} suppliers, {sum(t for *_, t in written):,.2f} USD")
    return result


def cmd_run(a):
    overrides = dict(L.parse_override(s) for s in (a.set or []))
    run = L.load_run(a.date or L.today_utc().isoformat(), out=a.out, overrides=overrides)
    if run.cfg.get('frozen') and not a.out and not a.force:
        raise L.StoreError(f'run {run.date} is frozen (its outputs are committed history); use --out DIR to rebuild elsewhere, or --force', 1)
    only = [s.strip() for s in a.only.split(',')] if a.only else None
    with L.RunLock():
        res = run_stages(run, only)
    return 6 if 'pdfs_skipped' in res else 0


# ----------------------------------------------------------------------------- init / validate

def _add_months(d, n):
    y, m = d.year, d.month + n
    while m <= 0:
        y, m = y - 1, m + 12
    while m > 12:
        y, m = y + 1, m - 12
    return dt.date(y, m, 1)


def new_config(D, kind, prev_full):
    iso = D.isoformat()
    cfg = dict(schema=1, run_date=iso, kind=kind, frozen=False, created_utc=dt.datetime.now(L.UTC).strftime('%Y-%m-%dT%H:%M:%SZ'),
               previous_run=prev_full, history_start=_add_months(D, -6).isoformat(),
               model=dict(window_days=61, rate_cap=1.5, min_active_days=7, min_pre_window_days=30, top_n=100, cover_rule='gap_aware'),
               sources=dict(loyverse_dir=f'data/loyverse/{iso}', woocommerce_dir=f'data/woocommerce/{iso}'),
               outputs=dict(model_dir=f'data/americas-stores/runs/{iso}', report=f'docs/americas-stores/purchasing-report-{iso}.md',
                            report_generator='v2', expiry=f'docs/americas-stores/expiry-check-{iso}.md',
                            delta=f'docs/americas-stores/refresh-{iso}.md', pdf_dir=f'docs/americas-stores/orders/{iso}',
                            pdf_name='purchase-list-{slug}.pdf'))
    if kind == 'web':
        cfg['model'] = dict(window_days=61)
        if prev_full:
            pf = L.read_json(L.run_dir(prev_full) / 'config.json')
            for k, v in pf.get('sources', {}).items():
                if k.startswith('loyverse'):
                    cfg['sources'][k] = v
        cfg['outputs'] = dict(delta=cfg['outputs']['delta'], model_dir=cfg['outputs']['model_dir'])
    return cfg


def carry_forward(prev_inputs, D, prev_run):
    p = prev_inputs or {}
    inp = dict(schema=1, as_of=D.isoformat(), carried_from=prev_run)
    budget = L.value(p.get('budget_usd'))
    inp['budget_usd'] = dict(value=budget, confirmed_on=None, note=f'carried from the {prev_run} run; confirm for this purchase' if budget else 'goods only, freight and duty excluded')
    for k in CARRY:
        if k in p:
            inp[k] = p[k]
    inp.setdefault('landed_factor', dict(value=1.10, confirmed_on=None))
    inp.setdefault('fx_mru_per_usd', dict(value=40.0, confirmed_on=None, note='assumption'))
    inp['this_purchase'] = dict(vessel=None, eta=None, confirmed_on=None)
    inp['next_purchase'] = dict(eta=None, basis=None, confirmed_on=None)
    safety = L.value(p.get('safety_days'), 21)
    inp['safety_days'] = dict(value=safety, confirmed_on=None, note='weeks of safety stock on top of the next arrival; confirm')
    inp['sailings'] = []
    inp['incoming'] = []
    inp['incoming_confirmed_on'] = None
    inp['priority_list'] = dict(confirmed_on=None, items=[])
    inp['screenshot_sets'] = []
    inp['previous_purchase'] = dict(run=prev_run, received=None)
    return inp


def cmd_init(a):
    D = L.parse_date(a.date or L.today_utc().isoformat())
    rd = L.run_dir(D)
    if (rd / 'config.json').exists() and not a.force:
        out(f'init: run {D} already exists ({L.rel(rd)}); nothing changed')
        return 0
    prev_full = L.previous_run(D, 'full')
    src = a.from_run or prev_full
    prev_inputs = L.read_json(L.run_dir(src) / 'owner-inputs.json') if src and (L.run_dir(src) / 'owner-inputs.json').is_file() else None
    dump_json(rd / 'config.json', new_config(D, a.kind, prev_full))
    ip = rd / 'owner-inputs.json'
    if a.kind == 'full' and (not ip.exists() or a.reset_inputs):
        dump_json(ip, carry_forward(prev_inputs, D, src))
        out(f'init: {a.kind} run {D} created in {L.rel(rd)}' + (f'; standing rules carried from {src}' if src else ''))
    else:
        out(f'init: {a.kind} run {D} config written in {L.rel(rd)}' + ('; existing owner answers kept' if ip.exists() else ''))
    return 0


def validate(run):
    """Owner inputs that are missing, unconfirmed or out of date, as interview questions."""
    if run.cfg.get('kind') == 'web' or run.cfg.get('frozen'):
        return []
    D, inp, q = run.date, run.inputs, []

    def ask(key, question, default=None, why=''):
        q.append(dict(key=key, question=question, default=default, why=why))
    tp, np_ = inp.get('this_purchase') or {}, inp.get('next_purchase') or {}
    this_eta = L.parse_date(tp['eta']) if tp.get('eta') else None
    if not this_eta or this_eta <= D:
        ask('this_purchase', 'Which vessel will this purchase load on, and on what date does it reach Nouakchott?',
            None, 'sets how long current stock must last' + (f'; the stored ETA {this_eta} is not in the future' if this_eta else ''))
    next_eta = L.parse_date(np_['eta']) if np_.get('eta') else None
    if not next_eta or (this_eta and next_eta <= this_eta):
        ask('next_purchase', 'When will the purchase after this one land in Nouakchott?',
            (this_eta + dt.timedelta(days=28)).isoformat() if this_eta else None, 'sets the coverage horizon (default: four weeks after this one)')
    b = inp.get('budget_usd') or {}
    if not b.get('confirmed_on') or b.get('value') is None:
        ask('budget_usd', 'What is the budget for this purchase, in USD of goods (freight and duty paid separately)?', L.value(b),
            'last run used ' + (f"{L.value(b):,} USD" if L.value(b) else 'no budget'))
    s = inp.get('safety_days') or {}
    if not s.get('confirmed_on'):
        days = int(L.value(s, 21))
        ask('safety_days', 'How many weeks of safety stock on top of the next arrival?', f'{days // 7} weeks' if days % 7 == 0 else f'{days} days',
            f'currently {days} days; each extra week raises every fast mover by about a week of sales')
    if not inp.get('incoming_confirmed_on'):
        ask('incoming', 'Is anything ordered or shipped but not yet received in the store? Name the vessel, ETA and packing list or PO for each lot.',
            'nothing in transit', 'in-transit units are never counted as stock on hand, but they reduce what must be bought')
    for lot in inp.get('incoming') or []:
        if lot.get('eta') and L.parse_date(lot['eta']) <= D:
            ask(f"incoming:{lot.get('lot')}", f"Lot {lot.get('lot')} was due on {lot['eta']}: has it been received in Loyverse?",
                'received: drop it from in-transit', 'a received lot counted as in transit would be counted twice')
    pl = inp.get('priority_list') or {}
    if not pl.get('confirmed_on'):
        ask('priority_list', 'Any priority products or screenshots for this purchase? They are funded before replenishment.',
            'none this time', 'the previous list belonged to the previous purchase and is not carried forward')
    pp = inp.get('previous_purchase') or {}
    if pp.get('run') and pp.get('received') is None:
        ask('previous_purchase', f"Did the purchase planned on {pp['run']} arrive, and was it received in Loyverse?",
            None, 'tells apart real sales from goods still on a ship')
    mp = run.model_path('master.json')
    if mp.is_file() and inp.get('cost_override'):
        M = {x['sku']: x for x in L.read_json(mp)}
        for sku, o in inp['cost_override'].items():
            x = M.get(sku)
            if x and o.get('when_loyverse_cost') is not None and x['cost_mru'] != o['when_loyverse_cost']:
                ask(f'cost_override:{sku}', f"Loyverse now shows cost {x['cost_mru']} MRU for {x['name'][:40]} ({sku}); the old override "
                    f"({o['mru']} MRU) has lapsed. Is the new Loyverse cost right?", 'use the Loyverse cost', o.get('reason', ''))
    return q


def cmd_validate(a):
    run = L.load_run(a.date or L.today_utc().isoformat(), need_receipts=False)
    q = validate(run)
    if a.json:
        out(json.dumps(q, indent=1, ensure_ascii=False))
    else:
        if not q:
            out(f'validate: owner inputs for {run.date} are complete')
        for i, x in enumerate(q, 1):
            out(f"{i}. [{x['key']}] {x['question']}" + (f" (default: {x['default']})" if x['default'] is not None else '') + (f" - {x['why']}" if x['why'] else ''))
    return 5 if q else 0


# ----------------------------------------------------------------------------- fetch

def cmd_fetch(a):
    """Pull raw data into dated folders. Loyverse needs a token (env var locally, proxy credential in the cloud)."""
    date = L.parse_date(a.date or L.today_utc().isoformat())
    since = a.since
    if not since:
        cfg_p = L.run_dir(date) / 'config.json'
        since = L.read_json(cfg_p).get('history_start') if cfg_p.is_file() else None
        since = since or _add_months(date, -6).isoformat()
    sources = ['woocommerce', 'loyverse'] if a.source == 'all' else [a.source]
    with L.RunLock():
        for src in sources:   # WooCommerce first: it needs no token, so a token problem still leaves fresh website data
            if src == 'woocommerce':
                import fetch_woocommerce
                fetch_woocommerce.fetch(date, log=None if a.quiet else out)
            else:
                import fetch_loyverse
                fetch_loyverse.fetch(date, since, auth=a.auth, log=None if a.quiet else out)
    return 0


# ----------------------------------------------------------------------------- check-secrets

SECRET_PATTERNS = [
    re.compile(r'(?i)\bbearer\s+(?!proxy-injected\b)([A-Za-z0-9._~+/=-]{16,})'),
    re.compile(r'(?i)(?:token|api[_-]?key|authorization|secret)["\']?\s*[:=]\s*["\']?([0-9a-f]{32})\b'),
]


def find_secrets(text, extra=()):
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        for rx in SECRET_PATTERNS:
            for m in rx.finditer(line):
                hits.append((i, m.group(1)))
        for lit in extra:
            if lit and lit in line:
                hits.append((i, lit))
    return hits


def cmd_check_secrets(a):
    """Fail if a token-like value is about to be committed (or is in the given files)."""
    extra = [t for t in [os.environ.get('LOYVERSE_TOKEN', '').strip()] if len(t) >= 8]
    found = []
    if a.paths:
        for p in a.paths:
            p = Path(p)
            files = [f for f in p.rglob('*') if f.is_file()] if p.is_dir() else [p]
            for f in files:
                try:
                    text = f.read_text(encoding='utf-8')
                except (UnicodeDecodeError, OSError):
                    continue
                found += [(L.rel(f), i, v) for i, v in find_secrets(text, extra)]
    else:
        diff = subprocess.run(['git', 'diff', '--cached', '-U0', '--no-color', '--text'], cwd=L.ROOT, capture_output=True, text=True,
                              encoding='utf-8', errors='replace').stdout
        current = None
        for line in diff.splitlines():
            if line.startswith('+++ '):
                current = line[6:] if line.startswith('+++ b/') else line[4:]
            elif line.startswith('+') and not line.startswith('+++'):
                found += [(current, 0, v) for _, v in find_secrets(line[1:], extra)]
    for f, i, v in found:
        out(f"SECRET? {f}{':' + str(i) if i else ''}: {v[:4]}... ({len(v)} chars)")
    out('check-secrets: nothing token-like found' if not found else f'check-secrets: {len(found)} suspicious value(s); do not commit')
    return 0 if not found else 1


# ----------------------------------------------------------------------------- verify

def cmd_verify(a):
    """Rebuild a frozen run in a temp folder and byte-compare with the committed outputs."""
    run_committed = L.load_run(a.date)
    tmp = Path(tempfile.mkdtemp(prefix='storectl-verify-'))
    try:
        run = L.load_run(a.date, out=tmp)
        with L.RunLock():
            run_stages(run, LEGACY_STAGES, quiet=True)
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

def _git(*args):
    try:
        r = subprocess.run(['git', *args], cwd=L.ROOT, capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else ''
    except (OSError, subprocess.SubprocessError):
        return ''


def _report_status(path):
    try:
        head = path.read_text(encoding='utf-8')[:600]
    except OSError:
        return 'not written'
    m = re.search(r'Status: (FINAL|PROVISIONAL)', head)
    return m.group(1).lower() if m else 'written'


def status_lines(brief=False):
    today = L.today_utc()
    cloud = os.environ.get('CLAUDE_CODE_REMOTE', '').lower() == 'true'
    lines = [f"today {today} (UTC); {'cloud session' if cloud else 'this computer'}; Python {sys.version.split()[0]}"]
    full, web = L.list_runs('full'), L.list_runs('web')
    if full:
        f = full[-1]
        run = L.load_run(f, need_receipts=False)
        m = run.src('loyverse', 'items').parent / 'manifest.json'
        man = L.read_json(m) if m.is_file() else {}
        age = (today - L.parse_date(f)).days
        rep = _report_status(run.doc_path('report', ''))
        q = validate(run)
        lines.append(f"latest full run: {f} ({age} days ago; report {rep}; Loyverse pulled {(man.get('pulled_utc') or run.cfg.get('pulled_on') or f)[:10]}, "
                     f"last receipt {(man.get('last_receipt') or run.cfg.get('last_receipt') or 'unknown')[:10]})" + (f"; {plural(len(q), 'open question')}" if q else ''))
    else:
        lines.append('latest full run: none')
    if web:
        lines.append(f'latest website-only snapshot: {web[-1]}')
    tok = os.environ.get('LOYVERSE_TOKEN', '').strip()
    if tok:
        lines.append('Loyverse token: set on this computer (value hidden)')
    elif cloud:
        lines.append('Loyverse token: comes from the cloud environment credential for api.loyverse.com (not visible here); fetch reports exit 3 if missing')
    else:
        lines.append('Loyverse token: NOT set (set LOYVERSE_TOKEN; see the store-control skill setup guide)')
    try:
        import reportlab
        lines.append(f'PDFs: reportlab {reportlab.Version}')
    except ImportError:
        lines.append('PDFs: reportlab NOT installed (pip install reportlab)')
    branch = _git('rev-parse', '--abbrev-ref', 'HEAD')
    dirty = [x for x in _git('status', '--porcelain', '--', 'data', 'docs').splitlines() if x.strip()]
    lines.append(f"git: branch {branch or 'unknown'}; {plural(len(dirty), 'uncommitted pipeline file')}")
    return lines if not brief else lines[:6]


def cmd_status(a):
    try:
        out('\n'.join(status_lines(a.brief)))
    except Exception as e:  # status must never fail: the skill shows it on every invocation
        out(f'status: incomplete ({type(e).__name__}: {e})')
    return 0


# ----------------------------------------------------------------------------- main

def parser():
    p = argparse.ArgumentParser(prog='storectl.py', description=__doc__.split('\n\n')[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('status', help='offline summary of runs and readiness')
    s.add_argument('--brief', action='store_true')
    s.set_defaults(fn=cmd_status)
    i = sub.add_parser('init', help='create runs/<date>/ with standing rules carried forward')
    i.add_argument('--date', help='run date (default: today, UTC)')
    i.add_argument('--kind', choices=['full', 'web'], default='full')
    i.add_argument('--from', dest='from_run', help='copy standing rules from this run (default: latest full run)')
    i.add_argument('--force', action='store_true', help='rewrite an existing run config (owner answers are kept)')
    i.add_argument('--reset-inputs', action='store_true', help='also replace owner-inputs.json with a fresh carry-forward (discards answers)')
    i.set_defaults(fn=cmd_init)
    v = sub.add_parser('validate', help='list missing or stale owner inputs as questions (exit 5 if any)')
    v.add_argument('--date')
    v.add_argument('--json', action='store_true')
    v.set_defaults(fn=cmd_validate)
    f = sub.add_parser('fetch', help='read-only pull of Loyverse and/or WooCommerce into dated folders')
    f.add_argument('--date', help='run date (default: today, UTC)')
    f.add_argument('--source', choices=['all', 'loyverse', 'woocommerce'], default='all')
    f.add_argument('--auth', choices=['auto', 'env', 'proxy'], default='auto', help='Loyverse token: env var, cloud proxy credential, or auto')
    f.add_argument('--since', help='first receipt day (default: the run history_start, else 6 months back)')
    f.add_argument('--quiet', action='store_true')
    f.set_defaults(fn=cmd_fetch)
    r = sub.add_parser('run', help='run pipeline stages for one date')
    r.add_argument('--date', help='run date (default: today, UTC)')
    r.add_argument('--only', help='comma-separated stages: ' + ','.join(STAGES))
    r.add_argument('--out', help='write outputs to this folder instead of the run paths')
    r.add_argument('--set', action='append', metavar='KEY=VALUE', help='override config (model.x=...) or inputs (inputs.x=...)')
    r.add_argument('--force', action='store_true', help='allow rewriting a frozen run in place')
    r.set_defaults(fn=cmd_run)
    c = sub.add_parser('check-secrets', help='scan staged changes (default) or paths for token-like values')
    c.add_argument('paths', nargs='*')
    c.set_defaults(fn=cmd_check_secrets)
    vf = sub.add_parser('verify', help='rebuild a frozen run in a temp folder and compare bytes')
    vf.add_argument('--date', default='2026-09-07')
    vf.add_argument('--keep', action='store_true')
    vf.set_defaults(fn=cmd_verify)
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
