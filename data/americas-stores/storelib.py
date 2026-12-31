"""Shared helpers for the America's Stores purchasing pipeline (standard library only).

A *run* is one purchasing analysis for one date D. It is described by two files under
``data/americas-stores/runs/<D>/``:

* ``config.json``       -- where the inputs are, where the outputs go, model settings;
* ``owner-inputs.json`` -- the owner's decisions (budget, vessel dates, in-transit lots,
                           priority list, screenshots, standing overrides).

Every script reads those two files through :func:`load_run`; nothing is hardcoded to a date.
"""
from __future__ import annotations

import calendar
import csv
import datetime as dt
import json
import os
import re
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent          # data/americas-stores
ROOT = HERE.parents[1]                           # repository root
RUNS = HERE / 'runs'
UTC = dt.timezone.utc
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


class StoreError(Exception):
    """An error the CLI reports with an exit code instead of a traceback."""

    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code


# ----------------------------------------------------------------------------- files

def read_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def _atomic(path, write, *, binary=False, newline=None):
    """Write via a temp file in the same folder, then rename: a crash never leaves half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f'.{path.name}.', suffix='.tmp', dir=path.parent)
    try:
        if binary:
            f = os.fdopen(fd, 'wb')
        else:
            f = os.fdopen(fd, 'w', encoding='utf-8', newline=newline)
        with f:
            write(f)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def write_json(path, obj, *, indent=1, ensure_ascii=False):
    """JSON exactly as the 7 September scripts wrote it: no trailing newline."""
    _atomic(path, lambda f: json.dump(obj, f, indent=indent, ensure_ascii=ensure_ascii), newline='\n')


def write_text(path, text: str):
    _atomic(path, lambda f: f.write(text), newline='\n')


def write_bytes(path, data: bytes):
    _atomic(path, lambda f: f.write(data), binary=True)


def write_csv(path, rows, fieldnames, *, delimiter='|', extrasaction='raise', rowfn=None):
    """Pipe-delimited CSV; newline='' keeps the csv module's CRLF rows, as committed."""
    def w(f):
        wr = csv.DictWriter(f, fieldnames=fieldnames, delimiter=delimiter, extrasaction=extrasaction)
        wr.writeheader()
        for r in rows:
            wr.writerow(rowfn(r) if rowfn else r)
    _atomic(path, w, newline='')


def rel(path) -> str:
    """Repository-relative path with forward slashes, for messages and manifests."""
    p = Path(path).resolve()
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


# ----------------------------------------------------------------------------- dates

def parse_date(s) -> dt.date:
    if isinstance(s, dt.date):
        return s
    if not isinstance(s, str) or not DATE_RE.match(s):
        raise StoreError(f'not a date (YYYY-MM-DD): {s!r}')
    return dt.date.fromisoformat(s)


def today_utc() -> dt.date:
    return dt.datetime.now(UTC).date()


def fmt_day(d, style='long') -> str:
    """'19 October 2026' (long), '19 Oct' (short), '19 Oct 2026' (medium)."""
    d = parse_date(d)
    if style == 'short':
        return f'{d.day} {calendar.month_abbr[d.month]}'
    if style == 'medium':
        return f'{d.day} {calendar.month_abbr[d.month]} {d.year}'
    return f'{d.day} {calendar.month_name[d.month]} {d.year}'


_TAG_YM = re.compile(r'^(\d{4})/(\d{1,2})$')     # 2026/09
_TAG_MY4 = re.compile(r'^(\d{1,2})/(\d{4})$')    # 9/2029
_TAG_MY2 = re.compile(r'^(\d{1,2})/(\d{2})$')    # 11/25


def parse_expiry_tag(tag):
    """Loyverse categories double as expiry months. Return (year, month) or None.

    Formats seen in the catalogue: 'YYYY/MM' (most), 'M/YYYY' ('9/2029'), 'MM/YY' ('11/25').
    Anything else (COSMETICS, Health, ...) is a real category and returns None.
    """
    if not tag:
        return None
    tag = str(tag).strip()
    for rx, order in ((_TAG_YM, 'ym'), (_TAG_MY4, 'my'), (_TAG_MY2, 'my2')):
        m = rx.match(tag)
        if not m:
            continue
        a, b = int(m.group(1)), int(m.group(2))
        year, month = (a, b) if order == 'ym' else (b, a) if order == 'my' else (2000 + b, a)
        return (year, month) if 1 <= month <= 12 else None
    return None


def month_key(year: int, month: int) -> str:
    return 'u_' + calendar.month_abbr[month].lower()


# ----------------------------------------------------------------------------- runs

def run_dir(date) -> Path:
    return RUNS / parse_date(date).isoformat()


def list_runs(kind=None):
    """Dates (ISO strings) of runs that have a config.json, oldest first."""
    out = []
    if RUNS.is_dir():
        for p in sorted(RUNS.iterdir()):
            if p.is_dir() and DATE_RE.match(p.name) and (p / 'config.json').is_file():
                if kind is None or read_json(p / 'config.json').get('kind') == kind:
                    out.append(p.name)
    return out


def previous_run(date, kind='full'):
    d = parse_date(date).isoformat()
    earlier = [r for r in list_runs(kind) if r < d]
    return earlier[-1] if earlier else None


def value(entry, default=None):
    """Owner inputs are stored as {"value": x, "confirmed_on": ...}; accept bare values too."""
    if isinstance(entry, dict) and 'value' in entry:
        return entry['value']
    return default if entry is None else entry


class Run:
    """One run: config + owner inputs + derived dates, and path helpers."""

    def __init__(self, date, cfg: dict, inputs: dict, out: Path | None = None):
        self.date = parse_date(date)
        self.cfg = cfg
        self.inputs = inputs
        self.dir = run_dir(self.date)
        self.out = Path(out).resolve() if out else None
        self._cache = {}
        self.derived = {}

    # -- settings
    @property
    def model(self) -> dict:
        return self.cfg.get('model', {})

    def inp(self, key, default=None):
        return value(self.inputs.get(key), default)

    # -- inputs
    def path(self, relpath) -> Path:
        p = Path(relpath)
        return p if p.is_absolute() else ROOT / p

    def src(self, system: str, name: str) -> Path:
        """Raw input file. system 'loyverse' or 'woocommerce'."""
        s = self.cfg.get('sources', {})
        explicit = s.get(f'{system}_{name}')
        if explicit:
            return self.path(explicit)
        base = s.get(f'{system}_dir') or f'data/{system}/{self.date.isoformat()}'
        return self.path(f'{base}/{name}.json')

    def receipts_path(self) -> Path:
        return self.src('loyverse', 'receipts')

    def receipts(self):
        if 'receipts' not in self._cache:
            self._cache['receipts'] = read_json(self.receipts_path())
        return self._cache['receipts']

    # -- outputs
    def model_path(self, name: str) -> Path:
        if self.out:
            return self.out / name
        return self.path(self.cfg.get('outputs', {}).get('model_dir') or f'data/americas-stores/runs/{self.date.isoformat()}') / name

    def doc_path(self, key: str, default: str) -> Path:
        o = self.cfg.get('outputs', {})
        target = o.get(key) or default
        if self.out:
            return self.out / Path(target).name
        return self.path(target)

    def pdf_path(self, slug: str) -> Path:
        o = self.cfg.get('outputs', {})
        name = (o.get('pdf_name') or 'purchase-list-{slug}.pdf').format(slug=slug, date=self.date.isoformat())
        if self.out:
            return self.out / 'orders' / name
        return self.path(o.get('pdf_dir') or f'docs/americas-stores/orders/{self.date.isoformat()}') / name


# ----------------------------------------------------------------------------- shelf simulation
# Owner rule: stock in transit is never stock on hand. A lot counts only from the day it lands.
# `lots` are (eta_day, units) with eta_day counted from the run date; the shelf never goes below zero.

def project(stock, rate, lots, day):
    """Units on the shelf `day` days after the run date, with no new purchase."""
    level, t = max(stock, 0), 0.0
    for eta, units in sorted(lots):
        eta = max(eta, 0)
        if eta > day:
            break
        level = max(level - rate * (eta - t), 0) + units
        t = eta
    return max(level - rate * (day - t), 0)


def first_empty_day(stock, rate, lots, horizon):
    """First day (float) before `horizon` on which the shelf is empty, or None."""
    if rate <= 0:
        return None
    level, t = max(stock, 0), 0.0
    for eta, units in sorted(lots):
        eta = max(eta, 0)
        if eta >= horizon:
            break
        empty_at = t + level / rate
        if empty_at < eta:
            return empty_at
        level = level - rate * (eta - t) + units
        t = eta
    empty_at = t + level / rate
    return empty_at if empty_at < horizon else None


def shelf_gaps(stock, rate, lots, horizon):
    """[(start_day, end_day)] when the shelf is empty before an incoming lot refills it."""
    gaps, level, t = [], max(stock, 0), 0.0
    for eta, units in sorted(lots):
        eta = max(eta, 0)
        if eta >= horizon:
            break
        if rate > 0:
            empty_at = t + level / rate
            if empty_at < eta:
                gaps.append((empty_at, eta))
                level = 0
            else:
                level -= rate * (eta - t)
        level += units
        t = eta
    return gaps


def first_receipt_day(receipts):
    days = [r['receipt_date'][:10] for r in receipts]
    return dt.date.fromisoformat(min(days)) if days else None


def derive(run: Run, *, need_receipts=True) -> dict:
    """Every date and horizon the model needs, computed from the run date and owner inputs.

    For 2026-09-07 this yields window 2026-07-09..2026-09-07, first receipt 2026-05-04,
    127 days of history, and horizons 42 / 70 / 91 days.
    """
    D = run.date
    m = run.model
    window_days = int(m.get('window_days', 61))
    window_start = D - dt.timedelta(days=window_days - 1)
    history_start = parse_date(run.cfg.get('history_start') or (D - dt.timedelta(days=182)).isoformat())
    d = dict(
        run_date=D,
        today_end=dt.datetime(D.year, D.month, D.day, 23, 59, 59, tzinfo=UTC),
        window_days=window_days,
        window_start=window_start,
        window_start_dt=dt.datetime(window_start.year, window_start.month, window_start.day, tzinfo=UTC),
        history_start=history_start,
        expiry_cutoff=(D.year, D.month),
    )
    months, y, mo = [], history_start.year, history_start.month
    while (y, mo) <= (D.year, D.month):
        months.append(((y, mo), month_key(y, mo)))
        y, mo = (y + 1, 1) if mo == 12 else (y, mo + 1)
    keys = [k for _, k in months]
    if len(set(keys)) != len(keys):
        raise StoreError('history_start is more than 12 months before the run date; month columns would collide')
    d['months'] = months
    if need_receipts:
        f0 = first_receipt_day(run.receipts()) or history_start
        d['f0'] = f0
        d['full_days'] = (D - f0).days + 1
    this_eta = (run.inputs.get('this_purchase') or {}).get('eta')
    next_eta = (run.inputs.get('next_purchase') or {}).get('eta')
    safety = run.inp('safety_days')
    d['this_eta'] = parse_date(this_eta) if this_eta else None
    d['next_eta'] = parse_date(next_eta) if next_eta else None
    if d['this_eta'] and d['next_eta'] and safety is not None:
        d['h_arrive'] = (d['this_eta'] - D).days
        d['h_next'] = (d['next_eta'] - D).days
        d['h_cover'] = d['h_next'] + int(safety)
        d['min_rate'] = int(run.inp('min_units_over_horizon', 6)) / d['h_cover']
    labels = run.cfg.get('labels', {})
    if 'pre_window' in labels:
        d['pre_window_label'] = labels['pre_window']
    elif need_receipts:
        last_pre = window_start - dt.timedelta(days=1)
        a, b = calendar.month_abbr[d['f0'].month], calendar.month_abbr[last_pre.month]
        d['pre_window_label'] = a if a == b else f'{a}-{b}'
    run.derived = d
    return d


def load_run(date, *, out=None, overrides=None, need_receipts=True) -> Run:
    """Load runs/<date>/config.json and owner-inputs.json, apply --set overrides, derive dates."""
    rd = run_dir(date)
    cfg_p, inp_p = rd / 'config.json', rd / 'owner-inputs.json'
    if not cfg_p.is_file():
        raise StoreError(f'no run for {parse_date(date).isoformat()}: {rel(cfg_p)} is missing (run "storectl.py init --date {parse_date(date).isoformat()}")')
    cfg = read_json(cfg_p)
    inputs = read_json(inp_p) if inp_p.is_file() else {}
    for k, v in (overrides or {}).items():
        _set_path(cfg if not k.startswith('inputs.') else inputs, k.split('.', 1)[1] if k.startswith('inputs.') else k, v)
    run = Run(date, cfg, inputs, out=out)
    derive(run, need_receipts=need_receipts)
    return run


def _set_path(obj, dotted, val):
    parts = dotted.split('.')
    for p in parts[:-1]:
        obj = obj.setdefault(p, {})
    obj[parts[-1]] = val


def parse_override(text: str):
    """'model.cover_rule=gap_aware' or 'inputs.budget_usd.value=5000' -> (key, value)."""
    if '=' not in text:
        raise StoreError(f'--set expects key=value, got {text!r}')
    k, v = text.split('=', 1)
    try:
        v = json.loads(v)
    except ValueError:
        pass
    return k.strip(), v


class RunLock:
    """Prevents two pipeline runs at once (Remote Control can start several sessions in one folder)."""

    def __init__(self, path=None):
        self.path = Path(path) if path else HERE / '.storectl.lock'
        self.fd = None

    def __enter__(self):
        try:
            self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise StoreError(f'another storectl run holds {rel(self.path)}; if no run is active, delete that file', 1)
        os.write(self.fd, f'{os.getpid()}\n'.encode())
        return self

    def __exit__(self, *exc):
        if self.fd is not None:
            os.close(self.fd)
            try:
                os.unlink(self.path)
            except FileNotFoundError:
                pass
        return False
