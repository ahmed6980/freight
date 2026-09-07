#!/usr/bin/env python3
"""One purchase-list PDF per provider, from forecast.json and envelope.json."""
import json, os, re, collections, datetime as dt
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, '..', '..', 'docs', 'americas-stores', 'orders'); os.makedirs(OUT, exist_ok=True)
pdfmetrics.registerFont(TTFont('DV', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
F = json.load(open(f'{D}/forecast.json')); E = json.load(open(f'{D}/envelope.json')); SM = json.load(open(f'{D}/forecast_summary.json')); S = {x['sku']: x for x in F}
RENAME = {'10011': 'Equal Original 100 packets', '10026': 'Equal Original 1000 packets', '10032': 'Splenda Stevia 100 packets'}
def latin(s):
    s = RENAME.get(s, s) if s in RENAME else s
    return re.sub(r'[^\x20-\x7E -ɏ–—’]+', ' ', s).strip()
sup = collections.defaultdict(list)
for x in F:
    if x['fund_qty']:
        sup[x['supplier'] or 'Unassigned'].append(dict(sku=x['sku'], name=latin(RENAME.get(x['sku'], x['name'])), qty=x['fund_qty'], unit=x['cost_usd'], line=x['fund_usd'], note=x['note'], block='replenishment', priority=x['priority'], stock=x['stock'], u60=x['u60'], est=False))
for e in E['priority'] + E['picture_extra']:
    if not e['usd']: continue
    s = S.get(e['sku'], {}).get('supplier') or ''; src = e['cost_source']
    k = 'DOLLAR TREE' if ('Dollar Tree' in src or s == 'DOLLAR TREE') else 'Burlington' if 'Burlington' in src else (s if s and s != 'SAMS CLUB' else 'SAMS CLUB')
    label = e.get('label') or e['note']
    sup[k].append(dict(sku=e['sku'], name=latin(label), qty=e['qty'], unit=e['usd_each'], line=e['usd'], note=e['note'], block='priority list / pictures', priority='OWNER', stock=e['stock'] if e['stock'] is not None else '', u60=e['u60'] if e['u60'] is not None else '', est='estimate' in src))
GUIDE = {'SAMS CLUB': "Quantities are store units. Toothpaste comes in 5-packs, so 226 Colgate Anticavity = 46 packs (230 tubes) and 91 MaxFresh = 19 packs (95 tubes); buy the pack count and let the count round up.",
         'DOLLAR TREE': "Quantities are units; Dollar Tree ships in cases of 12, 24 or 36. Order whole cases that reach the quantity shown. Every line carries the 63 MRU (1.57 USD) cost recorded in Loyverse; check the shelf price, which has risen at some Dollar Tree stores.",
         'Burlington': "Single units. Stock varies by store; if a Crest Scope One flavour is missing, put its quantity on the other flavours.",
         'Unassigned': "These lines have no supplier recorded in Loyverse. One A Day and Degree are Sam's Club or Walmart, Firefly toothbrushes are Dollar Tree, Equal 100-ct is Sam's. Record the supplier when the goods are received."}
NAMES = {'SAMS CLUB': "Sam's Club", 'DOLLAR TREE': 'Dollar Tree', 'AMAZON US': 'Amazon US', 'AAA WHOLESALE': 'AAA Wholesale', 'Unassigned': 'Lines without a supplier in Loyverse'}
ss = getSampleStyleSheet()
H = ParagraphStyle('h', parent=ss['Title'], fontName='DVB', fontSize=15, leading=18, alignment=0, spaceAfter=2)
B = ParagraphStyle('b', parent=ss['Normal'], fontName='DV', fontSize=8.5, leading=11)
C = ParagraphStyle('c', parent=B, fontSize=7.6, leading=9.2)
CB = ParagraphStyle('cb', parent=C, fontName='DVB')
SMALL = ParagraphStyle('s', parent=B, fontSize=7.5, leading=9.5, textColor=colors.HexColor('#444444'))
files = []
for k, v in sorted(sup.items(), key=lambda kv: -sum(r['line'] for r in kv[1])):
    v.sort(key=lambda r: (0 if r['block'] == 'replenishment' else 1, -r['line']))
    fn = os.path.join(OUT, f"purchase-list-{re.sub(r'[^a-z0-9]+', '-', k.lower()).strip('-')}-2026-09-07.pdf")
    doc = SimpleDocTemplate(fn, pagesize=landscape(A4), leftMargin=12*mm, rightMargin=12*mm, topMargin=12*mm, bottomMargin=12*mm,
                            title=f"America's Stores purchase list - {NAMES.get(k, k)}", author="America's Stores / Afimex Logistics")
    total = sum(r['line'] for r in v); units = sum(r['qty'] for r in v)
    story = [Paragraph(f"America's Stores — Purchase list: {NAMES.get(k, k)}", H),
             Paragraph(f"Prepared 7 September 2026 for the sailing after MAERSK PITTSBURGH (ETA Nouakchott about 19 October 2026). Total budget 4,000 USD of goods across all providers; this list: <b>{len(v)} lines, {units:,} units, {total:,.2f} USD</b>. Freight and duty (about 10 percent) are paid separately.", B),
             Spacer(1, 4)]
    if k in GUIDE: story += [Paragraph(GUIDE[k], SMALL), Spacer(1, 4)]
    head = ['#', 'SKU', 'Product', 'Qty', 'Unit USD', 'Line USD', 'Stock', 'Sold 60 d', 'Priority', 'Note']
    rows = [[Paragraph(h, CB) for h in head]]
    for i, r in enumerate(v, 1):
        rows.append([str(i), r['sku'], Paragraph(r['name'], C), str(r['qty']), f"{r['unit']:.2f}{' *' if r['est'] else ''}", f"{r['line']:.2f}", str(r['stock']), str(r['u60']), r['priority'], Paragraph(latin(r['note'])[:140], C)])
    rows.append(['', '', Paragraph('<b>Total</b>', C), f"{units:,}", '', f"{total:,.2f}", '', '', '', ''])
    t = Table(rows, colWidths=[8*mm, 16*mm, 80*mm, 11*mm, 16*mm, 17*mm, 14*mm, 16*mm, 18*mm, 77*mm], repeatRows=1)
    st = [('FONTNAME', (0, 0), (-1, -1), 'DV'), ('FONTSIZE', (0, 0), (-1, -1), 7.6), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dfe7f1')),
          ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#999999')), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('ALIGN', (3, 1), (7, -1), 'RIGHT'),
          ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f0f0f0')), ('FONTNAME', (0, -1), (-1, -1), 'DVB')]
    for i, r in enumerate(v, 1):
        if r['block'] != 'replenishment': st.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor('#fff7e0')))
        if r['priority'] == 'URGENT': st.append(('TEXTCOLOR', (8, i), (8, i), colors.HexColor('#b00000')))
    t.setStyle(TableStyle(st)); story.append(t)
    story += [Spacer(1, 6), Paragraph("* estimated cost: replace with the shelf price at purchase. Shaded rows are the owner's priority list and the screenshot products; white rows are replenishment of existing lines. URGENT = the line is empty before the goods land on 19 October. Create Loyverse SKUs for lines marked (new) before receipt. Prices and quantities come from Loyverse and WooCommerce data pulled on 7 September 2026; read-only, nothing was changed in either system.", SMALL)]
    if k == 'SAMS CLUB':
        story.append(Paragraph("<b>Conditions:</b> Colgate MaxFresh 206 g is bought only if the retail price moves to 200 MRU first (at 150 MRU it sells at landed cost). Colgate Anticavity runs out about 8 October; if the PITTSBURGH warehouse still accepts cartons, send it on PITTSBURGH. Confirm the AriZona flavours on SELETAR before buying any AriZona.", SMALL))
    doc.build(story); files.append(fn); print(os.path.basename(fn), len(v), 'lines', units, 'units', round(total, 2), 'USD')
print('TOTAL', round(sum(r['line'] for v in sup.values() for r in v), 2))
