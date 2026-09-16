# America's Stores — website delta, 7 to 16 September 2026

Partial refresh. The WooCommerce Store API is public and was pulled in full on 16 September
(`data/woocommerce/products-2026-09-16.json`, 931 products; `categories-2026-09-16.json`, 50 categories).
The Loyverse side could **not** be refreshed: no read-only token was available to this session, so
merchant, stores, categories, suppliers, items, inventory and receipts still date from 7 September
(last receipt 5 September). The 7 September files are left untouched so that
`purchasing-report-2026-09-07.md` stays reproducible.

Because only one of the two sides moved, nothing in the purchasing report has been recalculated.
What follows is evidence, not a revised recommendation.

## Availability moved backwards

| Measure | 7 Sep | 16 Sep | Change |
|---|---|---|---|
| Products listed | 929 | 931 | +2 (4 added, 2 removed) |
| In stock | 499 (53.7%) | 464 (49.8%) | −35 |
| Out of stock | 430 (46.3%) | 467 (50.2%) | +37 |

Thirty-six listings went from in stock to out of stock in nine days; two came back in. The site has
crossed the halfway line: more of the catalogue is now unavailable than available.

## Four new listings, all with no stock behind them

| ID | Product | Status |
|---|---|---|
| 2043 | Colgate Optic White Advanced Sparkling White Toothpaste 4.2 oz | Out of stock |
| 2041 | Head & Shoulders 2-in-1 Smooth & Silky Shampoo Conditioner 40 oz | Out of stock |
| 2039 | Garnier Fructis Sleek & Shine Kit, 2 Anti-Frizz Serums + Tamer | Out of stock |
| 2037 | Head & Shoulders Pure Sport 2-in-1 Shampoo Conditioner 40 fl oz | Out of stock |

Three of the four are on the owner's priority list (Head & Shoulders 2-in-1, Colgate Optic White
Stain Fighter / Sparkling White). The listings were created before the goods were bought, so they
add four more "Out of Stock" tiles to a site that already shows 467. Create the listing when the
purchase order is placed, not before; or keep it unpublished until the lot is received.

Removed: 1191 (The Spathecary exfoliating coconut body wash, a duplicate of 1183, which came back in
stock — the merge recommended in section 18 item 5 appears to have been done) and 599 (Arm & Hammer
talc-free foot powder, which also shows as SKU 282985 going out of stock; likely the same delisting).

## Price changes

One only: Dove Men + Care Ultra Hydra cream 75 ml (ID 1767), 100 → 250 MRU. None of the 57 price
mismatches or the ten-fold keying errors listed in section 18 item 2 has been corrected yet.

## Forecast check: what the model got right, and one defect it exposed

All 36 stockouts matched a line in `forecast.csv`. Four were called exactly:

| SKU | Product | Priority | Days cover at 7 Sep | Funded |
|---|---|---|---|---|
| 10140 | Secret Invisible Powder Fresh 2.6 oz | URGENT | 4 | 7 |
| 333613 | Antacid calcium carbonate 55 chew tabs | URGENT | 7 | 12 |
| 379595 | Power Stick Brazilian Mist body spray | URGENT | 17 | 12 |
| 358527 | Prosilk Moroccan Coconut shampoo 946 ml | URGENT | 3 | 24 |

Twenty-one lines carried the 9999 sentinel (no sales in the window, so no demand rate) and nine more
held 2 to 7 units against 0.1 to 1.1 sales a week. A single sale empties those; that is the long
tail behaving normally, not a forecast miss.

**The defect: `days_cover` adds in-transit units to on-hand units, so it cannot show a gap between
today and the arrival of SELETAR (ETA 21 September).** Two fast movers prove it:

| SKU | Product | On hand 7 Sep | Incoming | Weekly | `days_cover` shown | True on-hand cover |
|---|---|---|---|---|---|---|
| 395517 | Crest Scope Original mouthwash 250 ml | 3 | 48 | 7.0 | 51 (HIGH) | 3 days |
| 324586 | Colgate Ultra White with Charcoal 2.2 oz | 5 | 96 | 4.7 | 150 (OK) | 7 days |

Both sold strongly in the window (61 and 41 units in 60 days) and both are now out of stock on the
site, exactly as three and seven days of on-hand cover predicted. Labelling the second "OK" hid a
present-day shelf gap on a line selling 41 units in 60 days. When the model is re-run, report two
columns — cover on hand and cover including incoming — and set urgency from the first for the period
before the next vessel lands, from the second after it.

## Two divergences that need Loyverse to resolve

Two lines show out of stock on the site while the 7 September inventory held substantial quantities:
Advil Pain Reliever and Fever Reducer 2-pack (SKU 10173, 66 units, 0.8 a week) and Advil Liqui-Gels
200 mg (SKU 10233, 146 units, 1.6 a week). Nine days of sales at those rates cannot clear 66 or 146
units. Either the stock was recounted or written off, or the website flag is now wrong — which would
break the report's finding that the site mirrors Loyverse on every product. Both possibilities matter:
a write-off of 212 units is a loss to explain, and a broken stock flag hides saleable goods. Check
both SKUs in Loyverse before the next order.
