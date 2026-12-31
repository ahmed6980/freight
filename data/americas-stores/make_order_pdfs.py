#!/usr/bin/env python3
"""One purchase-list PDF per provider, from a run's forecast.json and envelope.json.

Usage: python3 storectl.py run --date YYYY-MM-DD --only pdfs
Needs reportlab (pip install reportlab). Fonts: DejaVu (Linux), Arial (Mac/Windows), or STORECTL_FONT_DIR;
falls back to the built-in Helvetica.
"""
from __future__ import annotations

import collections
import io
import os
import re
import sys
from pathlib import Path

from storelib import StoreError, fmt_day, read_json, write_bytes

NAMES = {'SAMS CLUB': "Sam's Club", 'DOLLAR TREE': 'Dollar Tree', 'AMAZON US': 'Amazon US', 'AAA WHOLESALE': 'AAA Wholesale',
         'Unassigned': 'Lines without a supplier in Loyverse'}
HEAD = ['#', 'SKU', 'Product', 'Qty', 'Unit USD', 'Line USD', 'Stock', 'Sold 60 d', 'Priority', 'Note']


def slug(key: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', key.lower()).strip('-')


def latin(s, rename=None):
    rename = rename or {}
    s = rename.get(s, s) if s in rename else s
    return re.sub(r'[^\x20-\x7E -ɏ–—’]+', ' ', s).strip()


def supplier_lists(run, F, E):
    """[(supplier key, rows)] ordered by value, rows ordered replenishment first then by line value."""
    rename = run.inputs.get('rename') or {}
    S = {x['sku']: x for x in F}
    sup = collections.defaultdict(list)
    for x in F:
        if x['fund_qty']:
            sup[x['supplier'] or 'Unassigned'].append(dict(
                sku=x['sku'], name=latin(rename.get(x['sku'], x['name'])), qty=x['fund_qty'], unit=x['cost_usd'], line=x['fund_usd'],
                note=x['note'], block='replenishment', priority=x['priority'], stock=x['stock'], u60=x['u60'], est=False))
    for e in E['priority'] + E['picture_extra']:
        if not e['usd']:
            continue
        s = S.get(e['sku'], {}).get('supplier') or ''
        src = e['cost_source']
        k = 'DOLLAR TREE' if ('Dollar Tree' in src or s == 'DOLLAR TREE') else 'Burlington' if 'Burlington' in src else (s if s and s != 'SAMS CLUB' else 'SAMS CLUB')
        label = e.get('label') or e['note']
        sup[k].append(dict(sku=e['sku'], name=latin(label), qty=e['qty'], unit=e['usd_each'], line=e['usd'], note=e['note'],
                           block='priority list / pictures', priority='OWNER', stock=e['stock'] if e['stock'] is not None else '',
                           u60=e['u60'] if e['u60'] is not None else '', est='estimate' in src))
    out = []
    for k, v in sorted(sup.items(), key=lambda kv: -sum(r['line'] for r in kv[1])):
        v.sort(key=lambda r: (0 if r['block'] == 'replenishment' else 1, -r['line']))
        out.append((k, v))
    return out


def _pack_guide(run, rows):
    packs = run.inputs.get('pack_sizes') or {}
    parts = []
    for r in rows:
        p = packs.get(r['sku'])
        if p and r['block'] == 'replenishment':
            n = -(-r['qty'] // p['size'])
            parts.append(f"{r['qty']} {p.get('short') or r['name'][:30]} = {n} packs ({n * p['size']} {p.get('unit', 'units')})")
    return ('Packs: ' + '; '.join(parts) + '. Buy the pack count and let the count round up.') if parts else ''


def texts(run, key, rows):
    """Intro, guide, footer and conditions for one supplier sheet. A run's config may fix them (legacy run)."""
    fixed = run.cfg.get('outputs', {}).get('pdf_text') or {}
    d, inp = run.derived, run.inputs
    budget = float(run.inp('budget_usd'))
    landed_pct = (float(run.inp('landed_factor')) - 1) * 100
    vessel = (inp.get('this_purchase') or {}).get('vessel') or 'the next sailing'
    eta = d.get('this_eta')
    pulled = run.cfg.get('pulled_on') or run.date.isoformat()
    intro = fixed.get('intro') or (
        f"Prepared {fmt_day(run.date)} for {vessel} (ETA Nouakchott about {fmt_day(eta) if eta else 'unknown'}). "
        f"Total budget {budget:,.0f} USD of goods across all providers; this list: <b>{{lines}} lines, {{units}} units, {{total}} USD</b>. "
        f"Freight and duty (about {landed_pct:.0f} percent) are paid separately.")
    notes = (inp.get('supplier_notes') or {}).get(key) or {}
    guide = (fixed.get('guide') or {}).get(key)
    if guide is None:
        guide = ' '.join(t for t in ('Quantities are store units.' if key == 'SAMS CLUB' else '', notes.get('guide', ''), _pack_guide(run, rows)) if t)
    land = f"{eta.day} {eta.strftime('%B')}" if eta else 'arrival'
    footer = fixed.get('footer') or (
        "* estimated cost: replace with the shelf price at purchase. Shaded rows are the owner's priority list and the screenshot products; "
        f"white rows are replenishment of existing lines. URGENT = the line is empty before the goods land on {land}. "
        f"Create Loyverse SKUs for lines marked (new) before receipt. Prices and quantities come from Loyverse and WooCommerce data pulled on "
        f"{fmt_day(pulled)}; read-only, nothing was changed in either system.")
    cond = (fixed.get('conditions') or {}).get(key)
    if cond is None:
        cond = conditions(run, rows)
    return dict(intro=intro, guide=guide, footer=footer, conditions=cond)


def conditions(run, rows):
    """Buying conditions derived from the run: flagship repricing rules and SKUs held for unconfirmed stock."""
    out = []
    flag = run.inputs.get('flagship') or {}
    skus = {r['sku'] for r in rows}
    for sku, f in flag.items():
        if sku in skus:
            out.append(f"SKU {sku}: {f['note']}.")
    return ('<b>Conditions:</b> ' + ' '.join(out)) if out else ''


def find_fonts():
    """Register a Unicode TrueType pair if one exists; return (regular, bold) font names."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    env = os.environ.get('STORECTL_FONT_DIR')
    home = Path.home()
    pairs = []
    if env:
        pairs.append((Path(env) / 'DejaVuSans.ttf', Path(env) / 'DejaVuSans-Bold.ttf'))
    pairs += [
        (Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')),
        (Path('/usr/share/fonts/dejavu/DejaVuSans.ttf'), Path('/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf')),
        (home / 'Library/Fonts/DejaVuSans.ttf', home / 'Library/Fonts/DejaVuSans-Bold.ttf'),
        (Path('/Library/Fonts/DejaVuSans.ttf'), Path('/Library/Fonts/DejaVuSans-Bold.ttf')),
        (Path('/System/Library/Fonts/Supplemental/Arial.ttf'), Path('/System/Library/Fonts/Supplemental/Arial Bold.ttf')),
        (Path('/Library/Fonts/Arial.ttf'), Path('/Library/Fonts/Arial Bold.ttf')),
        (Path(os.environ.get('WINDIR', r'C:\Windows')) / 'Fonts' / 'arial.ttf', Path(os.environ.get('WINDIR', r'C:\Windows')) / 'Fonts' / 'arialbd.ttf'),
    ]
    for reg, bold in pairs:
        if reg.is_file() and bold.is_file():
            try:
                pdfmetrics.registerFont(TTFont('DV', str(reg)))
                pdfmetrics.registerFont(TTFont('DVB', str(bold)))
                return 'DV', 'DVB'
            except Exception:  # unreadable or unsupported font file: try the next pair
                continue
    return 'Helvetica', 'Helvetica-Bold'


def render(key, rows, t, fonts) -> bytes:
    from reportlab import rl_config
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    rl_config.invariant = 1          # same data -> same bytes, so re-runs do not churn git
    reg, bold = fonts
    ss = getSampleStyleSheet()
    H = ParagraphStyle('h', parent=ss['Title'], fontName=bold, fontSize=15, leading=18, alignment=0, spaceAfter=2)
    B = ParagraphStyle('b', parent=ss['Normal'], fontName=reg, fontSize=8.5, leading=11)
    C = ParagraphStyle('c', parent=B, fontSize=7.6, leading=9.2)
    CB = ParagraphStyle('cb', parent=C, fontName=bold)
    SMALL = ParagraphStyle('s', parent=B, fontSize=7.5, leading=9.5, textColor=colors.HexColor('#444444'))
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=12 * mm, rightMargin=12 * mm, topMargin=12 * mm, bottomMargin=12 * mm,
                            title=f"America's Stores purchase list - {NAMES.get(key, key)}", author="America's Stores / Afimex Logistics")
    total = sum(r['line'] for r in rows)
    units = sum(r['qty'] for r in rows)
    story = [Paragraph(f"America's Stores — Purchase list: {NAMES.get(key, key)}", H),
             Paragraph(t['intro'].format(lines=len(rows), units=f'{units:,}', total=f'{total:,.2f}'), B),
             Spacer(1, 4)]
    if t['guide']:
        story += [Paragraph(t['guide'], SMALL), Spacer(1, 4)]
    table = [[Paragraph(h, CB) for h in HEAD]]
    for i, r in enumerate(rows, 1):
        table.append([str(i), r['sku'], Paragraph(r['name'], C), str(r['qty']), f"{r['unit']:.2f}{' *' if r['est'] else ''}", f"{r['line']:.2f}",
                      str(r['stock']), str(r['u60']), r['priority'], Paragraph(latin(r['note'])[:140], C)])
    table.append(['', '', Paragraph('<b>Total</b>', C), f'{units:,}', '', f'{total:,.2f}', '', '', '', ''])
    tb = Table(table, colWidths=[8 * mm, 16 * mm, 80 * mm, 11 * mm, 16 * mm, 17 * mm, 14 * mm, 16 * mm, 18 * mm, 77 * mm], repeatRows=1)
    st = [('FONTNAME', (0, 0), (-1, -1), reg), ('FONTSIZE', (0, 0), (-1, -1), 7.6), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dfe7f1')),
          ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#999999')), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('ALIGN', (3, 1), (7, -1), 'RIGHT'),
          ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f0f0f0')), ('FONTNAME', (0, -1), (-1, -1), bold)]
    for i, r in enumerate(rows, 1):
        if r['block'] != 'replenishment':
            st.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor('#fff7e0')))
        if r['priority'] == 'URGENT':
            st.append(('TEXTCOLOR', (8, i), (8, i), colors.HexColor('#b00000')))
    tb.setStyle(TableStyle(st))
    story.append(tb)
    story += [Spacer(1, 6), Paragraph(t['footer'], SMALL)]
    if t['conditions']:
        story.append(Paragraph(t['conditions'], SMALL))
    doc.build(story)
    return buf.getvalue()


def make_pdfs(run, F=None, E=None):
    """Write one PDF per supplier; return [(path, lines, units, total)]. Raises StoreError(6) without reportlab."""
    try:
        import reportlab  # noqa: F401
    except ImportError:
        raise StoreError('reportlab is not installed, so the supplier PDFs were skipped (pip install reportlab)', 6)
    F = F if F is not None else read_json(run.model_path('forecast.json'))
    E = E if E is not None else read_json(run.model_path('envelope.json'))
    fonts = find_fonts()
    lists = supplier_lists(run, F, E)
    written = []
    for key, rows in lists:
        path = run.pdf_path(slug(key))
        write_bytes(path, render(key, rows, texts(run, key, rows), fonts))
        written.append((path, len(rows), sum(r['qty'] for r in rows), round(sum(r['line'] for r in rows), 2)))
    # a run's own dated folder holds only this run's lists: drop sheets for suppliers no longer funded
    if not run.cfg.get('outputs', {}).get('pdf_dir') or run.out:
        keep = {p.name for p, *_ in written}
        folder = written[0][0].parent if written else None
        if folder and folder.is_dir():
            for old in folder.glob('purchase-list-*.pdf'):
                if old.name not in keep:
                    old.unlink()
    return written


if __name__ == '__main__':
    import storectl
    sys.exit(storectl.main(['run', *sys.argv[1:], '--only', 'pdfs']))
