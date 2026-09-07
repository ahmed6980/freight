# America's Stores — Purchasing Report, sailing after MAERSK PITTSBURGH (7 September 2026)

**Status: FINAL, built from live Loyverse and WooCommerce data pulled on 7 September 2026.** This report replaces the provisional analysis of the same date (`PROVISIONAL-purchasing-2026-09-07.md`), which was built from the 22 June export and projected most stock to zero. The live data show a materially different picture: the two Colgate lines that dominated the provisional shortlist are in stock today, and the real gaps are in oral care accessories, deodorants, Dollar Tree hair care and the Burlington Crest Scope range. Nothing in Loyverse or WooCommerce was modified; every call was a read.

All money is shown in Mauritanian ouguiya (MRU) as recorded in Loyverse and in US dollars at 40 MRU per USD. Loyverse costs are purchase prices in the USA; they do not include ocean freight, customs or handling, so every margin in this report is a **landed margin**: the owner confirmed on 7 September that freight and duty add 10 percent to goods value, and that figure is applied to every cost.

## 1. Decision summary

The PITTSBURGH cut-off has passed for store goods; the owner confirmed on 7 September that this purchase loads on the following vessel, which at the observed two-week cadence lands in Nouakchott about 19 October 2026 (42 days out). The budget is 4,000 USD of goods (raised from 3,000 on 7 September), with freight and duty of about 10 percent paid on top (about 400 USD). The recommendation is to spend **2,889.76 USD on 69 existing lines (1,536 units)** whose stock will not last until the purchase after this one lands (about 16 November) plus three weeks of safety, and **1,109.70 USD on the owner's priority list and the picture products** (694.97 USD priority list, 414.73 USD pictures). Total 3,999.46 USD. The purchase is split across Sam's Club (1,216.29 USD), Dollar Tree (959.02 USD) and Burlington (398.64 USD), with the balance on lines whose supplier is not recorded.

Five decisions matter more than any single line item:

1. **Do not restock Colgate MaxFresh 206 g beyond a half-order.** There are 343 tubes in stock (53 days of cover) and at 150 MRU the line earns 0 percent after the 10 percent landing cost: the number one unit seller is sold at cost. It is funded at 91 units, a two-week slice, on one condition: the retail price moves to 200 MRU before the order is placed. If the price stays at 150 MRU, do not buy it; the 343 tubes last until about 30 October and the following purchase can restock it.
2. **Colgate Anticavity 226 g is the real priority and will be empty before this purchase lands.** 126 in stock against 28 a week; it runs out around 8 October, eleven days before the vessel arrives. 226 units are funded; the only way to avoid the gap is to buy at Sam's Club immediately and put the cases on PITTSBURGH if the warehouse can still take them, or to accept the eleven days.
3. **The oral care accessories and deodorant gaps are wide.** 44 of the Top 100 will be out of stock before this purchase lands on 19 October even after SELETAR is received, and 25 are out today. Arm & Hammer towelettes, Grin Kiddo flossers, Lady Speed Stick, Brush Buddies toothpaste, the four Crest Scope One sprays, Dove Men and Gillette antiperspirants are all at zero.
4. **Stop buying into overstock.** 193 lines (2,545 units, about 401,000 MRU at cost) have not sold once since 4 May, and a further 137 lines carry more than 180 days of cover. Section 16 lists them. Nothing on those lists is funded.
5. **The website mirrors Loyverse exactly, so the website problem is a stock problem.** 430 of 929 products (46 percent) show out of stock. Fixing availability on the lines in section 11 lifts the site more than any redesign would.

## 2. Sources, windows and assumptions

| Source | What was pulled | Records |
|---|---|---|
| Loyverse API (read-only) | merchant, store, categories, suppliers, payment types, items with variants, inventory levels | 946 items, 946 variants, 1 store |
| Loyverse API (read-only) | all receipts since 1 May 2026 (first receipt found is 4 May) | 1466 receipts (7 refunds), 4 May to 5 Sep 2026 |
| WooCommerce Store API (public) | products (10 pages), categories | 929 products, 50 categories, 0 variable products |
| Repository | incoming SELETAR lots (Dollar Tree orders of 1 July, Sam's in-club receipt of 21 August) | 38 lines |
| Owner | priority list and 16 pictures supplied on 7 September | 24 + 16 items |

Raw JSON is committed under `data/loyverse/` and `data/woocommerce/`; the joined table is `data/americas-stores/master.csv`, the model output is `forecast.csv`, and the three scripts (`build_master.py`, `forecast.py`, `make_report.py`) regenerate everything.

| Assumption | Value | Reason |
|---|---|---|
| Sales window | 9 Jul to 7 Sep 2026 (61 days, last receipt 5 Sep) | as briefed |
| Demand rate | units in window ÷ 61 days; for lines at zero stock, units ÷ days the line was actually available (capped at 1.5× the raw rate) | a line that sold out on 25 August did not stop selling because demand fell |
| Lines with no sales in the window but sales in May–June and zero stock | May–June units ÷ days available | the Crest Scope One sprays and Colgate Baking Soda were sold out before 9 July |
| Arrival of this purchase | about 19 Oct 2026 (42 days) | owner: the purchase loads on the vessel after PITTSBURGH; two-week cadence observed (22 Jun, 20 Jul, 3 Aug, 21 Sep, 5 Oct) |
| Coverage horizon | 91 days from 7 Sep (through 7 Dec) | the purchase after this one lands about 16 Nov at the four-week purchasing cadence, plus 21 days safety stock |
| Safety stock | 21 days on every line | assumption; the owner has not set a figure. Each week added or removed moves the fast movers by about 7 percent of their 91-day need |
| Landed cost | goods cost × 1.10 | owner: freight and duty are 10 percent of goods value |
| Urgency | URGENT = stock + SELETAR incoming runs out before 19 Oct; HIGH = before 16 Nov; MEDIUM = before 7 Dec | — |
| Exchange rate | 40 MRU per USD | Loyverse costs are in MRU |
| Budget | 4,000 USD of goods; freight and duty are paid separately | confirmed by the owner, 7 September (raised from 3,000) |
| Wholesale lines excluded | Equal 1000-ct, Splenda 1000-ct and Stevia 500-ct, purified water (two SKUs), paper towels | bulk stock (3,775 bottles of water, 860 rolls) is not store demand |
| Generic "Article" line excluded | SKU 10224 | 194 units and 39,500 MRU in 60 days with no product identity |
| Secret deodorant cost | 135 MRU (June export) | Loyverse now shows 43.5 MRU, which is not a Sam's Club price |
| Funding rule | four-week slices in priority order; lines under 15 percent margin get one two-week slice; Dollar Tree in multiples of 12; lines needing fewer than 6 units are not funded unless in the Top 100 | spreads money across lines instead of sinking it into one |

## 3. Data integrity

The inventory is far cleaner than the June export suggested: only three lines are negative (against 41 in June) and the website stock flags agree with Loyverse on every one of the 929 products. The remaining problems are in master data, not in counts.

| # | Finding | Evidence | Consequence |
|---|---|---|---|
| 1 | Loyverse categories are used as expiry dates | 52 of 56 categories are dates (2024/11 … 9/2029); 570 items carry one, 302 carry none, and only 74 sit in Health, Home, GROCERY or COSMETICS | Category reporting inside Loyverse is impossible; this report uses the website categories instead |
| 2 | Stock tagged with a past expiry month | 107 in-stock lines (8,372 units, 404,754 MRU at cost) carry a tag of 2026/09 or earlier, including Colgate MaxFresh 10043 (343 units, 2026/08), Colgate Anticavity 10005 (126, 2026/06), Brush Buddies toothbrush 344227 (105, 2025/11), Canada Dry (94, 2025/07), Scope Outlast mouthwash (49, 2025/11) | Full list in `expiry-check-2026-09-07.md`. The owner confirmed on 7 September that the tags on the two Colgate tubes are stale, not real, so the 343 + 126 tubes are counted as saleable. The remaining lines, above all the single-lot 2025 beverages and candy, still need a shelf check. Expiry tags must be read in every future session |
| 3 | Generic "Article" sales | 194 units / 39,500 MRU in the 60-day window (5.7 percent of revenue), 481 units since May, at prices from 30 to 2,400 MRU | Those sales belong to real products whose stock is not being decremented; cashiers must scan or search, never ring "Article" |
| 4 | SKU numbers reused for different products | seven June SKUs now name other products: 10592 (Assured 5-blade razors → Hair Chemist Batana trio); 10657 (Excedrin Extra Strength 4 ct → Great Value decaf black tea); 10607 (Power Stick Intensity → Goya Sazón); 10666 (Thera pain relief cream → Great Value French Vanilla cappuccino); 10662 (E-Circuit AAA batteries → Great Value decaf iced tea); 10196 (Halls → Great Value classic roast instant coffee); 10660 (Quality Plus anti-diarrheal → Great Value cold brew iced tea) | History attached to those SKUs is polluted; the Dollar Tree lines now carry their DT item codes, which is the right fix. Never reuse a SKU |
| 5 | Missing costs | 185 items have no cost; 81 of them have stock or recent sales, including Kirkland minoxidil (top revenue line, 88,500 MRU in 60 days), Equal 500-ct (35,800 MRU), Dr Pepper, Alkaline water, Pepto Bismol | Margin unknown on the top revenue line; these lines cannot be budgeted |
| 6 | Cost entered per case instead of per unit | Via Natural Vitamin E oil cost 625 vs price 100; Seven Brands charcoal toothbrush 347.62 vs 200; Wizard odor eliminator 750 vs 200; Febreze 500 vs 150; Emergen-C 888 vs 500; Delta Home hand soap 63 vs price 10; magnesium glycinate 10099 cost 9,894 | 34 lines show negative margin; they are excluded from funding until corrected |
| 7 | Price mismatch between Loyverse and the website | 57 products; examples: Wise chips 200 vs 20, Olay Rose Water bar 750 vs 75, Delta Home hand soap 10 vs 100, Power Flex bags 10,008 vs 1,000, coconut oil 800 vs 500, Johnson's baby lotion 200 vs 600 | Customers see one price online and pay another in the store; the 10× errors are keying mistakes |
| 8 | Missing retail price | 50 items, including Dove Men bar soap 10166 (190 in stock, 28 sold in 60 days at 55 MRU cost), Aleve (86 in stock), Vaseline Aloe jelly (133), USB wall charger (346) | These sell at whatever the cashier types |
| 9 | No supplier recorded | 491 items; 87 of them sold in the last 60 days | Shopping lists in section 13 carry an "Unassigned" block that the buyer must place |
| 10 | Negative stock | 333837 People's Choice Vitamin E Softgels for I (-1); 10573 Centrum Silver Complete Multivitamin for (-1); 10045 Hershey's special Dark Chocolate Miniatu (-3) | Three lines; sales were rung before receipt |
| 11 | Names with typos on the website | "63 oz" for 6.3 oz, "whitennig", "Pepto Bilmol", "Sinkist", "Tootbruches", "trrth", "Shampooand", "CADITIONER" (six Spanish Garden products), "uggies" | Search on the site fails; section 18 |
| 12 | SELETAR receipts have no packing list | Burlington PO1069/1070, Amazon PO1072/1073 and Sam's PO1071 exist as photographs only; the Sam's in-club receipt has 13 lines, 8 of which have no Loyverse SKU (Pepsi, Poppi, Takis, Goldfish, Dole, Skittles, Capri Sun exists but at zero) | Create the SKUs before 21 September or the goods will be sold as "Article" |
| 13 | Duplicate products | Crest Scope mouthwash 395517 and 420561 ("Blue"); MaxFresh 10043 (206 g) and 315028 (70.8 g, 437 in stock); Firefly toothbrushes on four SKUs; three omega-3 SKUs; Power Flex bags twice | Split demand and overstock on one twin (315028 has 6,664 days of cover) |

## 4. Current inventory

Loyverse holds 946 items, of which 510 have positive stock, 432 are at zero and three are negative. Stock on hand is 18,893 units valued at 1,599,360 MRU at cost (39,984.00 USD) and 2,770,723 MRU at retail. Bulk lines distort those totals: purified water (3,775 + 127), Tylenol two-packs (1,689 + 638), paper towels (860), Fla-Vor-Ice (784) and the USB chargers and car adapters (346 + 349 + 276) account for 8,844 units on their own.

Of the 322 store lines that sold in the last 60 days, 72 are at zero stock today. Of the Top 100, 25 are out today, 37 will be out before 5 October and 57 before 23 November if nothing is bought (SELETAR included). The lines below are the largest stock-outs by 60-day units.

| SKU | Product | Sold 60 d | Per week | Sold out since | SELETAR |
|---|---|---|---|---|---|
| 367736 | Arm & Hammer Essentials Deodorant Towelettes, 30 ct | 53 | 7.7 | 2026-08-25 |  |
| 10240 | COCA-COLA ORIGINAL TASTE 355ML 12 FL.OZ | 50 | 8.6 | 2026-07-28 | 175 |
| 293033 | Brush Buddies Charcoal Infused Herbal Toothpaste, 3.5-o | 46 | 5.9 | 2026-09-01 | 120 |
| 10685 | Wise Chips Variety | 44 | 7.6 | 2026-07-11 | 50 |
| 366190 | Grin Kiddo Berry Awesome Flossers, 40-ct. | 44 | 6.3 | 2026-08-26 |  |
| 878616 | Lady Speed Stick Invisible Dry Shower Fresh Deodorant a | 42 | 7.2 | 2026-08-17 | 60 |
| 10568 | BODYARMOR Sports Drink | 24 | 4.1 | 2026-07-24 |  |
| 10045 | Hershey's special Dark Chocolate Miniatures Zero Sugar1 | 23 | 2.8 | 2026-09-03 |  |
| 10007 | Arizona mucho Mango Juice 591ML 20 FL OZ | 19 | 3.1 | 2026-08-20 |  |
| 10006 | DOVE MEN ANTIPERSPIRANT | 18 | 3.1 | 2026-08-15 |  |
| 10071 | AriZona Fruit Punch Juice 591ML 20 FL OZ | 15 | 2.1 | 2026-08-28 |  |
| 10011 | EQUAL Original سعرات حرارية، 100 قطعة | 14 | 1.7 | 2026-09-04 |  |
| 10158 | Degree Men Dry Protection Antiperspirant Cool Rush 2.7  | 13 | 2.2 | 2026-08-17 |  |
| 10022 | Gillette Cool Wave Clear Gel Men's Antiperspirant | 13 | 2.2 | 2026-07-18 |  |
| 10336 | Colgate total whitennig 6oz | 12 | 2.1 | 2026-07-17 |  |
| 10141 | Olay Ultra Moisture Renewal Blend Body Wash 1.03L 35 fl | 12 | 1.6 | 2026-08-28 |  |
| 10597 | Crest Scope One 4-Pack of Clear Mint Antibacterial Spra | 9 | 1.5 | 2026-07-16 |  |
| 10595 | Crest Scope One 4-Pack of PEPPERMint Breath Mist Sprays | 9 | 1.5 | 2026-07-14 |  |
| 10532 | Crest Scope One 4-Pack of CINNAMINT Breath Mist Sprays  | 8 | 1.4 | 2026-07-16 |  |
| 10165 | FIREFLY 3 PK TOOTHBRUSHES GARFIELD | 8 | 1.2 | 2026-08-22 |  |
| 207665 | April Bath And Shower Natural Bath Sponges | 7 | 1.1 | 2026-08-22 |  |
| 10254 | Pepto Bilmol | 7 | 1.1 | 2026-08-20 |  |
| 10243 | AriZona Watermelon Juice 591ML 20 FL OZ | 7 | 1.2 | 2026-07-27 |  |
| 10174 | One A Day Men's Multivitamin, Supplement Tablet 200 cou | 7 | 1.2 | 2026-08-17 |  |
| 358540 | PROSILK CONDITIONER SHEA BUTTER AND COCONUT 32FLOZ 946M | 6 | 1.0 | 2026-08-04 |  |

## 5. Incoming inventory

**MAERSK SELETAR 633E, container MRSU7070270, ETA 21 September 2026.** Dollar Tree PO1068 is itemised (24 lines, 1,446 units before the July returns of 45, 60, 264 and 195 USD, whose lines are unknown). The Sam's in-club receipt of 21 August is mapped to Loyverse where a SKU exists. Burlington and Amazon lots are not itemised and are counted as zero.

| SKU | Product | Incoming | Stock now | Per week | Days cover after receipt | Priority |
|---|---|---|---|---|---|---|
| 10244 | Juice Capri Sun 177 ML  6 FL OZ pouch | 200 | 0 | 0.0 | 9999 | NONE |
| 10240 | COCA-COLA ORIGINAL TASTE 355ML 12 FL.OZ | 175 | 0 | 8.6 | 142 | OK |
| 293033 | Brush Buddies Charcoal Infused Herbal Toothpaste,  | 120 | 0 | 5.9 | 143 | OK |
| 333751 | Swan Spring Mint Antiseptic Mouth Rinse, 16.9-oz.  | 120 | 7 | 2.2 | 408 | OK |
| 324586 | Colgate Ultra White with Charcoal Toothpaste 2.2 o | 96 | 5 | 4.7 | 150 | OK |
| 937533 | Halls Relief Menthol Cherry Cough Drops, 14-ct. Ba | 96 | 5 | 0.8 | 880 | OK |
| 333702 | LUMINANT UTRA SOFT 4 TOOTHBRUSHES W/ TRAVEL CAPS | 90 | 99 | 4.2 | 312 | OK |
| 405360 | Pain Relief cream arthritis & muscle | 80 | 27 | 0.0 | 9999 | NONE |
| 263907 | Dove Body Love Beauty Cream, 2.53 oz. Tins | 72 | 0 | 0.7 | 677 | OK |
| 334222 | Quality+Plus Anti-Diarrheal, 12 Caplets | 72 | 0 | 0.5 | 976 | OK |
| 225544 | Coralite Ultra-Strength Pain Relief Balm, 0.63 oz. | 72 | 54 | 0.6 | 1537 | OK |
| 202981 | Colgate 3 toothbrushes Classic Clean Soft-Bristle | 72 | 4 | 0.0 | 9999 | NONE |
| 10062 | SPRITE LEMON-LIME SODA SOFT DRINK 12 FLOZ 355ML | 70 | 0 | 0.0 | 9999 | NONE |
| 334116 | ValuHealth Daytime and Nighttime Cold & Flu Softge | 64 | 3 | 0.0 | 9999 | NONE |
| 878616 | Lady Speed Stick Invisible Dry Shower Fresh Deodor | 60 | 0 | 7.2 | 58 | HIGH |
| 10685 | Wise Chips Variety | 50 | 0 | 7.6 | 46 | HIGH |
| 125260 | Coralite Pain Relief Patches, 20-ct. Packs | 48 | 3 | 1.0 | 346 | OK |
| 331065 | Old Spice Pure Sport High Endurance Anti-Perspiran | 48 | 4 | 1.1 | 317 | OK |
| 379620 | XtraCare Non-Medicated Vapor Inhaler, 0.02 oz. | 48 | 62 | 0.2 | 3355 | OK |
| 395517 | Crest Scope Original Mouthwash 250ML | 48 | 3 | 7.0 | 51 | HIGH |
| 333838 | People's Choice Biotin Dietary Supplement Tablets, | 36 | 30 | 0.9 | 503 | OK |
| 333827 | People's Choice Vitamin B12 Tablets, 30-pc Pack | 36 | 32 | 0.5 | 1037 | OK |
| 333832 | People's Choice 1000 mg. Fish Oil Softgels, 18-ct. | 36 | 58 | 0.3 | 1911 | OK |
| 357953 | Power Stick Intensity Body Spray, 3.5 oz. | 36 | 16 | 0.5 | 793 | OK |
| 386911 | People's Choice Women's Iron Dietary Supplement, 3 | 36 | 0 | 0.0 | 9999 | NONE |
| 260709 | Palmer's Coconut Oil Formula Lip Balm | 36 | 27 | 1.8 | 240 | OK |
| 10208 | Dr.Pepper Soda Can | 35 | 61 | 2.5 | 266 | OK |
| 162631 | Luminant Plastic Travel Toothbrush Case, 2 pack | 24 | 0 | 0.2 | 1016 | OK |
| 10643 | Purina Friskies Wet Cat Food Gravy Pleasers Variet | 1 | 0 | 1.7 | 4 | URGENT |

AriZona (5 cases, 120 bottles, flavour unknown), Pepsi 36-can (3), Poppi (10 cases), Takis, Goldfish 36-ct, Dole pineapple (6 cases), Skittles fun size and bath tissue have no Loyverse SKU or no flavour split and are not netted. The three AriZona lines are therefore placed on hold rather than funded; if the 120 bottles are Fruit Punch, Mucho Mango and Watermelon, they cover about 8 weeks of the three lines combined.

**MAERSK PITTSBURGH 636E (already at the warehouse):** Equal 1000-ct orders 268–278 (about 1,504 boxes) and 19 packs of Member's Mark paper towels. Equal 1000-ct has 133 boxes in the store today (270 days of store cover); this is wholesale volume and is outside the store budget.

## 6. Projected inventory

Projection for the Top 100 without any new purchase, with SELETAR received on 21 September. Units are rounded; a zero means the line is expected to be empty on that date.

| # | SKU | Product | Stock now | +SELETAR | Per week | At 5 Oct | At 19 Oct (arrival) | At 16 Nov | At 7 Dec | Priority |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 10043 | Colgate MaxFresh Toothpaste Mini Breath Strip | 343 |  | 45.4 | 161 | 70 | 0 | 0 | HIGH |
| 2 | 10005 | COLGATE ANTICAVITY TOOTHPASTE 226 GR | 126 |  | 28.1 | 14 | 0 | 0 | 0 | URGENT |
| 3 | 10546 | SOUR PATCH KIDS and SWEDISH FISH CANDY, FUN S | 66 |  | 26.5 | 0 | 0 | 0 | 0 | URGENT |
| 4 | 203002 | Colgate 2-in-1 Whitening Toothpaste Gel and M | 9 |  | 12.3 | 0 | 0 | 0 | 0 | URGENT |
| 5 | 10431 | Kool-Aid Jammers | 91 |  | 11.1 | 46 | 24 | 0 | 0 | HIGH |
| 6 | 10686 | FLA-VOR-ICE Assorted Fruity Flavors | 784 |  | 10.9 | 740 | 719 | 675 | 642 | OK |
| 7 | 10498 | Equal 500 Packets | 56 |  | 10.7 | 13 | 0 | 0 | 0 | URGENT |
| 8 | 10750 | Lulu Plantain Variety Pack Chips, 1.4 oz | 31 |  | 9.9 | 0 | 0 | 0 | 0 | URGENT |
| 9 | 395517 | Crest Scope Original Mouthwash 250ML | 3 | 48 | 7.0 | 23 | 9 | 0 | 0 | HIGH |
| 10 | 10287 | Hershey's  Chocolate candy Miniatures Zero Su | 29 |  | 6.2 | 4 | 0 | 0 | 0 | URGENT |
| 11 | 367736 | Arm & Hammer Essentials Deodorant Towelettes, | 0 |  | 7.7 | 0 | 0 | 0 | 0 | URGENT |
| 12 | 10240 | COCA-COLA ORIGINAL TASTE 355ML 12 FL.OZ | 0 | 175 | 8.6 | 141 | 123 | 89 | 63 | OK |
| 13 | 10245 | Poland Spring 100% Natural Spring Water  500M | 17 |  | 5.7 | 0 | 0 | 0 | 0 | URGENT |
| 14 | 344227 | Brush Buddies Bamboo Charcoal Toothbrush | 105 |  | 5.6 | 83 | 71 | 49 | 32 | OK |
| 15 | 293033 | Brush Buddies Charcoal Infused Herbal Toothpa | 0 | 120 | 5.9 | 97 | 85 | 61 | 44 | OK |
| 16 | 366190 | Grin Kiddo Berry Awesome Flossers, 40-ct. | 0 |  | 6.3 | 0 | 0 | 0 | 0 | URGENT |
| 17 | 10685 | Wise Chips Variety | 0 | 50 | 7.6 | 20 | 5 | 0 | 0 | HIGH |
| 18 | 878616 | Lady Speed Stick Invisible Dry Shower Fresh D | 0 | 60 | 7.2 | 31 | 17 | 0 | 0 | HIGH |
| 19 | 778151 | Kirkland, 5% Minoxidil Extra Strength for Men | 36 |  | 4.7 | 17 | 8 | 0 | 0 | HIGH |
| 20 | 324586 | Colgate Ultra White with Charcoal Toothpaste  | 5 | 96 | 4.7 | 82 | 73 | 54 | 40 | OK |
| 21 | 10157 | Crest Complete Scope Outlast Ultra Toothpaste | 8 |  | 4.5 | 0 | 0 | 0 | 0 | URGENT |
| 22 | 333702 | LUMINANT UTRA SOFT 4 TOOTHBRUSHES W/ TRAVEL C | 99 | 90 | 4.2 | 172 | 164 | 147 | 134 | OK |
| 23 | 10999 | Organic Virgin Coconut Oil 56 FL OZ 1.66L | 32 |  | 4.1 | 15 | 7 | 0 | 0 | HIGH |
| 24 | 358527 | PROSILK SHAMPOO MOROCCAN COCONUT 32FLOZ 946ML | 2 |  | 4.0 | 0 | 0 | 0 | 0 | URGENT |
| 25 | 10252 | Tylenol PM Extra Strength, Acetaminophen 500m | 638 |  | 4.0 | 622 | 614 | 598 | 586 | OK |
| 26 | 10004 | CREST KIDS TOOTHPASTE | 228 |  | 3.4 | 214 | 207 | 194 | 183 | OK |
| 27 | 10172 | TYLENOL Extra Strength Pain Reliever & Fever  | 1689 |  | 3.3 | 1,676 | 1,669 | 1,656 | 1,646 | OK |
| 28 | 10166 | Dove Men Care Bodyand Face Bar Soap Extra Fre | 190 |  | 3.2 | 177 | 171 | 158 | 148 | OK |
| 29 | 10241 | CANADA DRY CAFFEINE FREE GINGER ALE 355ML 12  | 94 |  | 3.2 | 81 | 75 | 62 | 52 | OK |
| 30 | 10340 | Member's Mark Alkaline water | 94 |  | 3.1 | 82 | 75 | 63 | 54 | OK |
| 31 | 10568 | BODYARMOR Sports Drink | 0 |  | 4.1 | 0 | 0 | 0 | 0 | URGENT |
| 32 | 10440 | Advil PM Pain Reliever and Fever Reducer,  (P | 49 |  | 2.8 | 38 | 32 | 21 | 13 | OK |
| 33 | 10045 | Hershey's special Dark Chocolate Miniatures Z | -3 |  | 2.8 | 0 | 0 | 0 | 0 | URGENT |
| 34 | 10208 | Dr.Pepper Soda Can | 61 | 35 | 2.5 | 86 | 81 | 71 | 63 | OK |
| 35 | 317200 | April Bath and Shower Bath Puff with Wooden H | 35 |  | 2.3 | 26 | 21 | 12 | 5 | OK |
| 36 | 10382 | Huggies Baby Wipes Natural Care | 6 |  | 2.3 | 0 | 0 | 0 | 0 | URGENT |
| 37 | 10748 | Sparkling Ice LIFE SAVERS Variety Pack, 17 fl | 4 |  | 2.3 | 0 | 0 | 0 | 0 | URGENT |
| 38 | 10349 | Disposable Food Gloves, 500 ct. | 5 |  | 2.2 | 0 | 0 | 0 | 0 | URGENT |
| 39 | 333751 | Swan Spring Mint Antiseptic Mouth Rinse, 16.9 | 7 | 120 | 2.2 | 118 | 114 | 105 | 99 | OK |
| 40 | 10204 | Dove Beauty Bar Soap, Original White, 3.75 oz | 9 |  | 2.2 | 0 | 0 | 0 | 0 | URGENT |
| 41 | 10007 | Arizona mucho Mango Juice 591ML 20 FL OZ | 0 |  | 3.1 | 0 | 0 | 0 | 0 | URGENT |
| 42 | 10006 | DOVE MEN ANTIPERSPIRANT | 0 |  | 3.1 | 0 | 0 | 0 | 0 | URGENT |
| 43 | 358533 | PROSILK ESSENTIAL OIL INFUSED 2N1 ALOE VERA   | 29 |  | 2.1 | 21 | 17 | 8 | 2 | OK |
| 44 | 333613 | ANTACID CALCIUM CARBONATE 55 CHEW TABLETS 500 | 2 |  | 2.1 | 0 | 0 | 0 | 0 | URGENT |
| 45 | 420561 | Crest Scope Original Mouthwash 250ML Blue | 25 |  | 2.1 | 17 | 13 | 4 | 0 | MEDIUM |
| 46 | 260709 | Palmer's Coconut Oil Formula Lip Balm | 27 | 36 | 1.8 | 56 | 52 | 45 | 39 | OK |
| 47 | 325981 | XtraCare Antibacterial Hand Sanitizer, 8 FL O | 34 |  | 1.7 | 27 | 24 | 17 | 12 | OK |
| 48 | 10071 | AriZona Fruit Punch Juice 591ML 20 FL OZ | 0 |  | 2.1 | 0 | 0 | 0 | 0 | URGENT |
| 49 | 10042 | Bathtissue Premium 2-Ply Toilet Paper 9 rolls | 125 |  | 1.6 | 119 | 115 | 109 | 104 | OK |
| 50 | 10140 | Secret Invisible Antiperspirant and Deodorant | 1 |  | 1.6 | 0 | 0 | 0 | 0 | URGENT |
| 51 | 333831 | People's Choice Melatonin Dietary Supplement  | 24 |  | 1.6 | 18 | 14 | 8 | 3 | OK |
| 52 | 10011 | EQUAL Original سعرات حرارية، 100 قطعة | 0 |  | 1.7 | 0 | 0 | 0 | 0 | URGENT |
| 53 | 10233 | Advil Liqui-Gels Pain/Fever Solubilized Ibupr | 146 |  | 1.6 | 140 | 136 | 130 | 125 | OK |
| 54 | 10021 | Dove BODY WASH DEEP MOISTURE 905 ML | 15 |  | 1.5 | 9 | 6 | 0 | 0 | MEDIUM |
| 55 | 10051 | Irish Spring Body Wash for Men, Original Clea | 39 |  | 1.5 | 33 | 30 | 24 | 20 | OK |
| 56 | 10158 | Degree Men Dry Protection Antiperspirant Cool | 0 |  | 2.2 | 0 | 0 | 0 | 0 | URGENT |
| 57 | 10022 | Gillette Cool Wave Clear Gel Men's Antiperspi | 0 |  | 2.2 | 0 | 0 | 0 | 0 | URGENT |
| 58 | 319863 | Swan 70% Isopropyl Alcohol, 16-oz. 473 ML | 8 |  | 1.5 | 2 | 0 | 0 | 0 | URGENT |
| 59 | 10141 | Olay Ultra Moisture Renewal Blend Body Wash 1 | 0 |  | 1.6 | 0 | 0 | 0 | 0 | URGENT |
| 60 | 10776 | Listerine Pocket Paks Breath Strips, Cool Min | 6 |  | 1.4 | 0 | 0 | 0 | 0 | URGENT |
| 61 | 10336 | Colgate total whitennig 6oz | 0 |  | 2.1 | 0 | 0 | 0 | 0 | URGENT |
| 62 | 403981 | COLGATE ANTICAVITY TOOTHPASTE FOR SENSITIVE T | 12 |  | 1.4 | 6 | 4 | 0 | 0 | HIGH |
| 63 | 358531 | PROSILK SHAMPOO SHEA BUTTER AND COCONUT 32FLO | 1 |  | 1.4 | 0 | 0 | 0 | 0 | URGENT |
| 64 | 388718 | Delta Home Hand Soap WATER MELON BASIL 16OOZ  | 4 |  | 1.4 | 0 | 0 | 0 | 0 | URGENT |
| 65 | 114901 | Advil 200-mg. Ibuprofen Tablets, 6-ct. Boxes | 11 |  | 1.4 | 5 | 3 | 0 | 0 | HIGH |
| 66 | 10263 | CARESS  soap DAILY SILK | 125 |  | 1.4 | 119 | 117 | 111 | 107 | OK |
| 67 | 10778 | Equate 3% Hydrogen Peroxide, 32 fl oz 946ml | 13 |  | 1.3 | 8 | 5 | 0 | 0 | MEDIUM |
| 68 | 10153 | Dove Beauty Bar Soap Cool Moisture, 3.75 oz | 27 |  | 1.3 | 22 | 19 | 14 | 11 | OK |
| 69 | 937534 | Halls Honey-Lemon Menthol Cough & Through Rel | 94 |  | 1.1 | 89 | 87 | 83 | 79 | OK |
| 70 | 331065 | Old Spice Pure Sport High Endurance Anti-Pers | 4 | 48 | 1.1 | 47 | 45 | 41 | 37 | OK |
| 71 | 10162 | Dove Beauty Bar Soap, Sensitive Skin, 3.75 oz | 81 |  | 1.1 | 76 | 74 | 70 | 66 | OK |
| 72 | 10597 | Crest Scope One 4-Pack of Clear Mint Antibact | 0 |  | 1.5 | 0 | 0 | 0 | 0 | URGENT |
| 73 | 10595 | Crest Scope One 4-Pack of PEPPERMint Breath M | 0 |  | 1.5 | 0 | 0 | 0 | 0 | URGENT |
| 74 | 166213 | Halls IMMUNE SYSTEM Defense Vitamin C Drops,  | 3 |  | 1.0 | 0 | 0 | 0 | 0 | URGENT |
| 75 | 125260 | Coralite Pain Relief Patches, 20-ct. Packs | 3 | 48 | 1.0 | 47 | 45 | 41 | 38 | OK |
| 76 | 357951 | Power Stick Cool Blast Body Spray, 3.5 oz. | 10 |  | 1.0 | 6 | 4 | 0 | 0 | HIGH |
| 77 | 10290 | MeiJei Pure Hand Cream | 236 |  | 1.0 | 232 | 230 | 226 | 223 | OK |
| 78 | 10532 | Crest Scope One 4-Pack of CINNAMINT Breath Mi | 0 |  | 1.4 | 0 | 0 | 0 | 0 | URGENT |
| 79 | 102486 | Arm & Hammer Baking Soda,  453 g 1 Pound | 83 |  | 0.9 | 79 | 77 | 74 | 71 | OK |
| 80 | 333838 | People's Choice Biotin Dietary Supplement Tab | 30 | 36 | 0.9 | 62 | 60 | 57 | 54 | OK |
| 81 | 10159 | Hometex Cotton Lightweight Hand Towels 41cmX6 | 15 |  | 0.9 | 11 | 9 | 6 | 3 | OK |
| 82 | 382593 | Luminant Soft-Bristles Toothbrushes for Kids, | 115 |  | 0.9 | 111 | 109 | 106 | 103 | OK |
| 83 | 10165 | FIREFLY 3 PK TOOTHBRUSHES GARFIELD | 0 |  | 1.2 | 0 | 0 | 0 | 0 | URGENT |
| 84 | 10562 | Olay body science beauty bar b3+ | 33 |  | 0.9 | 29 | 27 | 24 | 21 | OK |
| 85 | 10174 | One A Day Men's Multivitamin, Supplement Tabl | 0 |  | 1.2 | 0 | 0 | 0 | 0 | URGENT |
| 86 | 10439 | EQUAL100 ct Calorie Sweetener Tablets, 100 ct | 167 |  | 0.8 | 164 | 162 | 159 | 157 | OK |
| 87 | 937533 | Halls Relief Menthol Cherry Cough Drops, 14-c | 5 | 96 | 0.8 | 98 | 96 | 93 | 91 | OK |
| 88 | 357955 | Power Stick Soft Floral Body Spray for Her, 3 | 22 |  | 0.8 | 19 | 17 | 14 | 12 | OK |
| 89 | 207665 | April Bath And Shower Natural Bath Sponges | 0 |  | 1.1 | 0 | 0 | 0 | 0 | URGENT |
| 90 | 346249 | CORALITE DELUXE PLASTIC BANDAGE 110 ASSORTED  | 11 |  | 0.8 | 8 | 6 | 3 | 1 | OK |
| 91 | 10254 | Pepto Bilmol | 0 |  | 1.1 | 0 | 0 | 0 | 0 | URGENT |
| 92 | 379595 | Power Stick Brazilian Mist Body Spray for Her | 2 |  | 0.8 | 0 | 0 | 0 | 0 | URGENT |
| 93 | 10536 | Vaseline Lip Original | 48 |  | 0.8 | 45 | 43 | 40 | 38 | OK |
| 94 | 10243 | AriZona Watermelon Juice 591ML 20 FL OZ | 0 |  | 1.2 | 0 | 0 | 0 | 0 | URGENT |
| 95 | 10173 | Advil Pain Reliever and Fever Reducer,  (Pack | 66 |  | 0.8 | 63 | 61 | 58 | 56 | OK |
| 96 | 10325 | Dove Men Care Body and Face Wash Extra Fresh  | 4 |  | 0.7 | 1 | 0 | 0 | 0 | URGENT |
| 97 | 10333 | Shampoo Shea Moisture Mango & carrot Kids | 2 |  | 0.7 | 0 | 0 | 0 | 0 | URGENT |
| 98 | 403396 | Seven Brands Bath Bamboo Charcoal-Infused Too | 45 |  | 0.7 | 42 | 41 | 38 | 36 | OK |
| 99 | 10756 | Great Value Creamy Peanut Butter, 454gr 1LB | 7 |  | 0.7 | 4 | 3 | 0 | 0 | MEDIUM |
| 100 | 358540 | PROSILK CONDITIONER SHEA BUTTER AND COCONUT 3 | 0 |  | 1.0 | 0 | 0 | 0 | 0 | URGENT |

## 7. Category availability

Categories are the website's nine parent categories; stock and sales are Loyverse. Availability is the share of SKUs with positive stock. Oral Care produces 29 percent of 60-day store revenue from 8 percent of the SKUs and has the worst availability of the large categories.

| Category | SKUs | In stock | Availability | Units on hand | SKUs sold 60 d | Units 60 d | Revenue 60 d MRU | Sold-out lines | Lines needing stock | Funded USD |
|---|---|---|---|---|---|---|---|---|---|---|
| Oral Care | 75 | 31 | 41% | 1,773 | 36 | 1266 | 173,318 | 12 | 30 | 1,810.11 |
| Food & Beverages | 144 | 71 | 49% | 6,654 | 45 | 1198 | 152,898 | 9 | 29 | 128.24 |
| Hair Care | 114 | 62 | 54% | 576 | 37 | 168 | 130,440 | 8 | 20 | 94.20 |
| Body & Bath | 156 | 90 | 57% | 2,400 | 62 | 459 | 75,195 | 13 | 32 | 474.37 |
| Health & Pharmacy | 181 | 95 | 52% | 3,781 | 60 | 369 | 49,280 | 10 | 28 | 257.14 |
| Home & Household | 76 | 50 | 65% | 1,687 | 38 | 179 | 32,340 | 5 | 15 | 76.40 |
| Phone & Electronics | 78 | 47 | 60% | 1,334 | 28 | 41 | 22,225 | 12 | 23 | 30.00 |
| Face & Makeup | 84 | 42 | 50% | 561 | 17 | 54 | 11,090 | 2 | 7 | 0.00 |
| Baby & Kids | 21 | 11 | 52% | 25 | 3 | 27 | 4,600 | 0 | 2 | 19.30 |
| (not on website) | 16 | 11 | 68% | 102 | 2 | 2 | 1,700 | 1 | 2 | 0.00 |

## 8. Subcategory availability

| Category | Subcategory | SKUs | In stock | Availability | Units 60 d | Revenue 60 d MRU | Sold-out lines | Lines needing stock | Funded USD |
|---|---|---|---|---|---|---|---|---|---|
| (not on website) | (no subcategory) | 16 | 11 | 68% | 2 | 1,700 | 1 | 2 | 0.00 |
| Baby & Kids | Baby Care | 10 | 4 | 40% | 7 | 2,600 | 0 | 1 | 0.00 |
| Baby & Kids | Diapers & Wipes | 11 | 7 | 63% | 20 | 2,000 | 0 | 1 | 19.30 |
| Body & Bath | Deodorants & Body Sprays | 18 | 8 | 44% | 194 | 26,150 | 6 | 10 | 300.76 |
| Body & Bath | Shaving & Bath Accessories | 46 | 21 | 45% | 103 | 22,060 | 4 | 10 | 77.52 |
| Body & Bath | Body Wash & Shower Gel | 37 | 23 | 62% | 28 | 15,400 | 3 | 6 | 70.00 |
| Body & Bath | Soap & Hand Wash | 26 | 21 | 80% | 111 | 8,685 | 0 | 4 | 26.09 |
| Body & Bath | Body Lotions & Creams | 29 | 17 | 58% | 23 | 2,900 | 0 | 2 | 0.00 |
| Face & Makeup | Face Creams & Cleansers | 35 | 28 | 80% | 45 | 7,590 | 1 | 4 | 0.00 |
| Face & Makeup | Serums & Dark Spot Care | 12 | 4 | 33% | 4 | 2,400 | 0 | 0 | 0.00 |
| Face & Makeup | Makeup & Lips | 21 | 7 | 33% | 1 | 700 | 0 | 2 | 0.00 |
| Face & Makeup | Face Wipes & Makeup Remover | 15 | 2 | 13% | 4 | 400 | 1 | 1 | 0.00 |
| Face & Makeup | Soap & Hand Wash | 1 | 1 | 100% | 0 | 0 | 0 | 0 | 0.00 |
| Food & Beverages | Cooking Essentials & Sweeteners | 21 | 13 | 61% | 120 | 79,690 | 2 | 6 | 23.00 |
| Food & Beverages | Breakfast & Pantry | 26 | 14 | 53% | 121 | 42,850 | 0 | 5 | 4.96 |
| Food & Beverages | Beverages | 30 | 17 | 56% | 412 | 19,893 | 5 | 9 | 34.82 |
| Food & Beverages | Snacks, Chocolate & Candy | 53 | 14 | 26% | 538 | 8,515 | 2 | 8 | 65.46 |
| Food & Beverages | Tea, Coffee & Creamers | 14 | 13 | 92% | 7 | 1,950 | 0 | 1 | 0.00 |
| Hair Care | Shampoo & Conditioner | 61 | 34 | 55% | 147 | 118,540 | 6 | 15 | 94.20 |
| Hair Care | Shampoo & Conditioner Sets | 22 | 13 | 59% | 7 | 8,400 | 1 | 3 | 0.00 |
| Hair Care | Hair Oils & Serums | 25 | 13 | 52% | 9 | 2,900 | 0 | 0 | 0.00 |
| Hair Care | Styling, Curls & Accessories | 6 | 2 | 33% | 5 | 600 | 1 | 2 | 0.00 |
| Health & Pharmacy | Vitamins & Supplements | 82 | 32 | 39% | 62 | 20,800 | 5 | 11 | 149.30 |
| Health & Pharmacy | First Aid & Antiseptics | 44 | 30 | 68% | 116 | 12,100 | 3 | 10 | 61.52 |
| Health & Pharmacy | Pain & Fever Relief | 27 | 19 | 70% | 132 | 8,780 | 0 | 2 | 0.00 |
| Health & Pharmacy | Digestive Health | 6 | 2 | 33% | 28 | 4,000 | 1 | 2 | 18.84 |
| Health & Pharmacy | Soap & Hand Wash | 2 | 1 | 50% | 20 | 2,500 | 1 | 1 | 8.64 |
| Health & Pharmacy | Cold, Cough & Allergy | 10 | 9 | 90% | 11 | 1,100 | 0 | 1 | 18.84 |
| Health & Pharmacy | Collagen & Beauty Supplements | 6 | 1 | 16% | 0 | 0 | 0 | 1 | 0.00 |
| Health & Pharmacy | Feminine & Personal Health | 2 | 1 | 50% | 0 | 0 | 0 | 0 | 0.00 |
| Health & Pharmacy | Snacks, Chocolate & Candy | 2 | 0 | 0% | 0 | 0 | 0 | 0 | 0.00 |
| Home & Household | Kitchen, Paper & Disposables | 15 | 12 | 80% | 113 | 18,090 | 1 | 2 | 67.50 |
| Home & Household | Cleaning Products | 26 | 17 | 65% | 26 | 7,500 | 2 | 5 | 0.00 |
| Home & Household | Home & Car Maintenance | 8 | 5 | 62% | 14 | 2,300 | 1 | 1 | 8.90 |
| Home & Household | Air Fresheners | 8 | 5 | 62% | 13 | 1,950 | 1 | 5 | 0.00 |
| Home & Household | Cooking Essentials & Sweeteners | 1 | 1 | 100% | 8 | 1,200 | 0 | 0 | 0.00 |
| Home & Household | Pet Supplies | 13 | 7 | 53% | 4 | 1,100 | 0 | 2 | 0.00 |
| Home & Household | Laundry | 5 | 3 | 60% | 1 | 200 | 0 | 0 | 0.00 |
| Oral Care | Toothpaste | 19 | 10 | 52% | 937 | 121,468 | 2 | 8 | 1,109.10 |
| Oral Care | Mouthwash & Breath | 16 | 7 | 43% | 134 | 27,600 | 5 | 12 | 519.84 |
| Oral Care | Toothbrushes | 29 | 10 | 34% | 132 | 17,950 | 4 | 7 | 29.13 |
| Oral Care | Floss & Oral Accessories | 11 | 4 | 36% | 63 | 6,300 | 1 | 3 | 152.04 |
| Phone & Electronics | Charging Cables | 56 | 32 | 57% | 25 | 11,800 | 8 | 18 | 0.00 |
| Phone & Electronics | Chargers & Adapters | 13 | 6 | 46% | 13 | 10,125 | 4 | 5 | 30.00 |
| Phone & Electronics | Batteries & Accessories | 9 | 9 | 100% | 3 | 300 | 0 | 0 | 0.00 |

The weakest shelves relative to their sales are Deodorants & Body Sprays (44 percent available, 6 of 13 selling lines sold out), Toothbrushes (34 percent), Floss & Oral Accessories (36 percent, 63 units sold from two lines), Mouthwash & Breath (43 percent, 5 sold out) and Snacks (26 percent available but 538 units sold from 8 lines). Face Wipes (13 percent), Makeup (33 percent), Collagen (16 percent) and Charging Cables (57 percent, 8 sold out) are weak shelves with weak sales and should not be rebuilt with this budget.

## 9. Sales, 9 July to 7 September 2026

In the 61-day window the store issued 746 sale receipts for 3,980 units and 703,236 MRU (17,580.90 USD), an average basket of 943 MRU. Cost of goods recorded on the receipts was 382,875 MRU, a gross margin of 46 percent, but that figure is flattered by the lines with no cost (minoxidil, Equal 500-ct and "Article" alone are 163,800 MRU of revenue with zero recorded cost). Excluding them, the recorded gross margin is about 29 percent before freight and duty.

| Month | Receipts | Units | Revenue MRU | Average basket MRU |
|---|---|---|---|---|
| 2026-05 | 243 | 1,494 | 224,615 | 924 |
| 2026-06 | 410 | 2,320 | 346,780 | 846 |
| 2026-07 | 401 | 2,635 | 479,563 | 1,196 |
| 2026-08 | 328 | 1,608 | 270,585 | 825 |
| 2026-09 | 77 | 332 | 63,828 | 829 |

July was the best month on record in this data set and August fell 44 percent from it; the weekly series shows the drop starting in the week of 6 August and holding at about half of July's level since. That coincides with the stock-outs in section 4 (the Crest Scope One sprays, Wise chips, Coca-Cola, BodyArmor, Gillette and Colgate Total all sold out between 11 and 28 July).

| Week from | Receipts | Units | Revenue MRU |
|---|---|---|---|
| 2026-07-09 | 101 | 797 | 113,203 |
| 2026-07-16 | 89 | 480 | 72,160 |
| 2026-07-23 | 123 | 599 | 99,335 |
| 2026-07-30 | 102 | 504 | 135,580 |
| 2026-08-06 | 56 | 223 | 49,275 |
| 2026-08-13 | 75 | 287 | 47,415 |
| 2026-08-20 | 77 | 518 | 75,055 |
| 2026-08-27 | 74 | 362 | 72,455 |
| 2026-09-03 | 49 | 210 | 38,758 |

Payments in the window: Bankily 448,688 MRU, Cash 156,010 MRU, Sedad 45,765 MRU, Masrvi 22,740 MRU, BimBank 18,215 MRU, Credit 4,740 MRU, BCI 2,530 MRU, Website 2,100 MRU, Fatimetou Credit 1,890 MRU, Mohameden Credit 558 MRU. Website orders were three receipts (5 units) in the whole period since May; the website is a catalogue, not a sales channel.

Top 25 lines by revenue in the window:

| SKU | Product | Units | Revenue MRU | Recorded margin | Stock | Days cover |
|---|---|---|---|---|---|---|
| 778151 | Kirkland, 5% Minoxidil Extra Strength for Men, Top | 41 | 88,500 | 100% | 36 | 54 |
| 10043 | Colgate MaxFresh Toothpaste Mini Breath Strips, Co | 396 | 59,370 | 9% | 343 | 53 |
| 10498 | Equal 500 Packets | 93 | 35,800 | 100% | 56 | 37 |
| 10005 | COLGATE ANTICAVITY TOOTHPASTE 226 GR | 245 | 29,388 | 25% | 126 | 31 |
| 10999 | Organic Virgin Coconut Oil 56 FL OZ 1.66L | 36 | 27,700 | 9% | 32 | 54 |
| 10026 | EQUAL Original سعرات حرارية، 1000 قطعة | 30 | 21,000 | 17% | 133 | 270 |
| 10130 | Splenda Zero Calorie Sweetener Packets 1000 ct | 19 | 20,790 | 13% | 193 | 620 |
| 203002 | Colgate 2-in-1 Whitening Toothpaste Gel and Mouthw | 107 | 10,700 | 37% | 9 | 5 |
| 10122 | Member's Mark Purified Water 16.9FLOZ 500ML, 40 pk | 13 | 6,500 | 57% | 127 | 596 |
| 10041 | Paper Towels150 Sheetsroll | 63 | 6,290 | 32% | 860 | 833 |
| 395517 | Crest Scope Original Mouthwash 250ML | 61 | 6,100 | 37% | 3 | 51 |
| 10067 | Anker [2-Pack] USB C Charger, Nano Charger 20W Wal | 4 | 6,000 | 13% | 11 | 168 |
| 10141 | Olay Ultra Moisture Renewal Blend Body Wash 1.03L  | 12 | 6,000 | 20% | 0 | 0 |
| 10157 | Crest Complete Scope Outlast Ultra Toothpaste 63 o | 39 | 5,820 | 22% | 8 | 13 |
| 10174 | One A Day Men's Multivitamin, Supplement Tablet 20 | 7 | 5,500 | 24% | 0 | 0 |
| 367736 | Arm & Hammer Essentials Deodorant Towelettes, 30 c | 53 | 5,300 | 37% | 0 | 0 |
| 10021 | Dove BODY WASH DEEP MOISTURE 905 ML | 13 | 5,200 | 3% | 15 | 70 |
| 10051 | Irish Spring Body Wash for Men, Original Clean, 88 | 13 | 5,160 | 31% | 39 | 183 |
| 344227 | Brush Buddies Bamboo Charcoal Toothbrush | 49 | 4,900 | 37% | 105 | 131 |
| 10776 | Listerine Pocket Paks Breath Strips, Cool Mint, 24 | 12 | 4,800 | 33% | 6 | 30 |
| 293033 | Brush Buddies Charcoal Infused Herbal Toothpaste,  | 46 | 4,590 | 37% | 0 | 143 |
| 10006 | DOVE MEN ANTIPERSPIRANT | 18 | 4,500 | 8% | 0 | 0 |
| 366190 | Grin Kiddo Berry Awesome Flossers, 40-ct. | 44 | 4,400 | 37% | 0 | 0 |
| 878616 | Lady Speed Stick Invisible Dry Shower Fresh Deodor | 42 | 4,200 | 37% | 0 | 58 |
| 10042 | Bathtissue Premium 2-Ply Toilet Paper 9 rolls, 235 | 14 | 4,200 | 18% | 125 | 545 |

## 10. Demand forecast

Across the 436 store lines with any sales since May, 150 are URGENT (empty before this purchase lands on 19 October), 29 are HIGH (empty before the following purchase lands about 16 November), 9 are MEDIUM and 188 are covered through 7 December. Buying every unit of every need would cost about 8,479.10 USD, more than twice the budget, which is why the funding rule spreads four-week slices across lines in priority order instead of filling the first line to the horizon.

The rate basis column in section 11 states how each line's demand was measured. Lines at zero stock are measured over the days they were actually on the shelf, capped at one and a half times the raw window rate; the cap matters for Wise chips (44 units in the first week of July then nothing), Colgate Total, Gillette and the Crest Scope One sprays, all of which would otherwise be projected at unrealistic rates.

Seasonality cannot be measured from four months of receipts. Two effects are visible and were not modelled: the July peak in cold drinks and candy (Sour Patch 261 in June, 151 in July, 77 in August) and the August collapse that follows the stock-outs. Demand for the beverage lines should be re-read once SELETAR's Coca-Cola, Pepsi, Sprite, Dr Pepper and AriZona are on the shelf.

## 11. Top 100 with recommended quantities

Ranked by units sold in the window (store lines only; the six wholesale lines and "Article" are excluded). The Top 100 sold 3,096 of 3,597 store units (86 percent) and 437,743 of 593,953 MRU. "Need" is 91-day demand less stock and SELETAR incoming. "Margin" is the landed margin at the website price after the 10 percent freight and duty. "Buy" is the funded quantity. 48 of the 100 are funded; the rest are either covered, on hold, or blocked by a missing cost.

| # | SKU | Product | Supplier | Subcategory | Stock | SELETAR | Sold 60 d | Per wk | Days cover | Need | Priority | Cost USD | Landed margin | Buy | USD | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 10043 | Colgate MaxFresh Toothpaste Mini Breath Strips,  | SAMS CLUB | Toothpaste | 343 |  | 396 | 45.4 | 53 | 248 | HIGH | 3.40 | 0% | 91 | 309.40 | sold at cost at 150 MRU; buy ONLY if repriced to 200 MRU bef |
| 2 | 10005 | COLGATE ANTICAVITY TOOTHPASTE 226 GR | SAMS CLUB | Toothpaste | 126 |  | 245 | 28.1 | 31 | 240 | URGENT | 2.25 | 18% | 226 | 508.50 |  |
| 3 | 10546 | SOUR PATCH KIDS and SWEDISH FISH CANDY, FUN SIZE | SAMS CLUB | Snacks, Chocolate & Ca | 66 |  | 231 | 26.5 | 17 | 279 | URGENT | 0.12 | 45% | 214 | 25.68 |  |
| 4 | 203002 | Colgate 2-in-1 Whitening Toothpaste Gel and Mout | DOLLAR TREE | Toothpaste | 9 |  | 107 | 12.3 | 5 | 151 | URGENT | 1.57 | 31% | 120 | 188.40 |  |
| 5 | 10431 | Kool-Aid Jammers | SAMS CLUB | Beverages | 91 |  | 97 | 11.1 | 57 | 54 | HIGH | 0.08 | 82% | 54 | 4.32 |  |
| 6 | 10686 | FLA-VOR-ICE Assorted Fruity Flavors | SAMS CLUB | Snacks, Chocolate & Ca | 784 |  | 95 | 10.9 | 503 |  | OK | 0.07 | 34% |  |  |  |
| 7 | 10498 | Equal 500 Packets | — | Breakfast & Pantry | 56 |  | 93 | 10.7 | 37 | 83 | URGENT | — | — |  |  | no cost in Loyverse: cannot budget |
| 8 | 10750 | Lulu Plantain Variety Pack Chips, 1.4 oz | SAMS CLUB | Snacks, Chocolate & Ca | 31 |  | 86 | 9.9 | 22 | 98 | URGENT | 0.53 | 42% | 40 | 21.20 |  |
| 9 | 395517 | Crest Scope Original Mouthwash 250ML | DOLLAR TREE | Mouthwash & Breath | 3 | 48 | 61 | 7.0 | 51 | 40 | HIGH | 1.57 | 31% | 36 | 56.52 |  |
| 10 | 10287 | Hershey's  Chocolate candy Miniatures Zero Sugar | — | Snacks, Chocolate & Ca | 29 |  | 54 | 6.2 | 33 | 52 | URGENT | 0.23 | 1% | 13 | 2.99 | landed margin 1%: reprice |
| 11 | 367736 | Arm & Hammer Essentials Deodorant Towelettes, 30 | DOLLAR TREE | Deodorants & Body Spra | 0 |  | 53 | 7.7 | 0 | 101 | URGENT | 1.57 | 31% | 72 | 113.04 |  |
| 12 | 10240 | COCA-COLA ORIGINAL TASTE 355ML 12 FL.OZ | — | Beverages | 0 | 175 | 50 | 8.6 | 142 |  | OK | 0.70 | 23% |  |  |  |
| 13 | 10245 | Poland Spring 100% Natural Spring Water  500ML 1 | SAMS CLUB | Beverages | 17 |  | 50 | 5.7 | 21 | 58 | URGENT | 0.23 | 50% | 23 | 5.29 |  |
| 14 | 344227 | Brush Buddies Bamboo Charcoal Toothbrush | DOLLAR TREE | Toothbrushes | 105 |  | 49 | 5.6 | 131 |  | OK | 1.57 | 31% |  |  |  |
| 15 | 293033 | Brush Buddies Charcoal Infused Herbal Toothpaste | DOLLAR TREE | Toothpaste | 0 | 120 | 46 | 5.9 | 143 |  | OK | 1.57 | 31% |  |  |  |
| 16 | 366190 | Grin Kiddo Berry Awesome Flossers, 40-ct. | DOLLAR TREE | Floss & Oral Accessori | 0 |  | 44 | 6.3 | 0 | 82 | URGENT | 1.57 | 31% | 72 | 113.04 |  |
| 17 | 10685 | Wise Chips Variety | SAMS CLUB | Snacks, Chocolate & Ca | 0 | 50 | 44 | 7.6 | 46 | 49 | HIGH | 0.35 | 23% | 31 | 10.85 |  |
| 18 | 878616 | Lady Speed Stick Invisible Dry Shower Fresh Deod | DOLLAR TREE | Deodorants & Body Spra | 0 | 60 | 42 | 7.2 | 58 | 34 | HIGH | 1.57 | 31% | 34 | 53.38 |  |
| 19 | 778151 | Kirkland, 5% Minoxidil Extra Strength for Men, T | SAMS CLUB | Shampoo & Conditioner | 36 |  | 41 | 4.7 | 54 | 26 | HIGH | — | — |  |  | no cost in Loyverse: cannot budget |
| 20 | 324586 | Colgate Ultra White with Charcoal Toothpaste 2.2 | DOLLAR TREE | Toothpaste | 5 | 96 | 41 | 4.7 | 150 |  | OK | 1.57 | 31% |  |  |  |
| 21 | 10157 | Crest Complete Scope Outlast Ultra Toothpaste 63 | SAMS CLUB | Toothpaste | 8 |  | 39 | 4.5 | 13 | 51 | URGENT | 2.92 | 14% | 9 | 26.28 | landed margin 14%: reprice |
| 22 | 333702 | LUMINANT UTRA SOFT 4 TOOTHBRUSHES W/ TRAVEL CAPS | DOLLAR TREE | Toothbrushes | 99 | 90 | 37 | 4.2 | 312 |  | OK | 1.57 | 31% |  |  |  |
| 23 | 10999 | Organic Virgin Coconut Oil 56 FL OZ 1.66L | SAMS CLUB | Cooking Essentials & S | 32 |  | 36 | 4.1 | 54 | 22 | HIGH | 17.48 | -54% |  |  | landed cost 769 > price 500 MRU: fix cost/price before reord |
| 24 | 358527 | PROSILK SHAMPOO MOROCCAN COCONUT 32FLOZ 946ML | DOLLAR TREE | Shampoo & Conditioner | 2 |  | 35 | 4.0 | 3 | 51 | URGENT | 1.57 | 31% | 24 | 37.68 |  |
| 25 | 10252 | Tylenol PM Extra Strength, Acetaminophen 500mg P | AMAZON US | Pain & Fever Relief | 638 |  | 35 | 4.0 | 1112 |  | OK | 0.45 | 1% |  |  | landed margin 1%: reprice |
| 26 | 10004 | CREST KIDS TOOTHPASTE | SAMS CLUB | Toothpaste | 228 |  | 30 | 3.4 | 464 |  | OK | 1.62 | 28% |  |  |  |
| 27 | 10172 | TYLENOL Extra Strength Pain Reliever & Fever Red | AMAZON US | Pain & Fever Relief | 1689 |  | 29 | 3.3 | 3553 |  | OK | 0.23 | 50% |  |  |  |
| 28 | 10166 | Dove Men Care Bodyand Face Bar Soap Extra Fresh  | — | Soap & Hand Wash | 190 |  | 28 | 3.2 | 414 |  | OK | 1.38 | 14% |  |  | landed margin 14%: reprice |
| 29 | 10241 | CANADA DRY CAFFEINE FREE GINGER ALE 355ML 12 FL  | — | Beverages | 94 |  | 28 | 3.2 | 205 |  | OK | 0.60 | 34% |  |  |  |
| 30 | 10340 | Member's Mark Alkaline water | — | Beverages | 94 |  | 27 | 3.1 | 212 |  | OK | — | — |  |  |  |
| 31 | 10568 | BODYARMOR Sports Drink | SAMS CLUB | Beverages | 0 |  | 24 | 4.1 | 0 | 54 | URGENT | 0.83 | 27% | 17 | 14.11 |  |
| 32 | 10440 | Advil PM Pain Reliever and Fever Reducer,  (Pack | AMAZON US | Pain & Fever Relief | 49 |  | 24 | 2.8 | 125 |  | OK | 0.38 | 18% |  |  |  |
| 33 | 10045 | Hershey's special Dark Chocolate Miniatures Zero | AMAZON US | Snacks, Chocolate & Ca | -3 |  | 23 | 2.8 | -7 | 40 | URGENT | 0.23 | 1% | 6 | 1.38 | landed margin 1%: reprice |
| 34 | 10208 | Dr.Pepper Soda Can | — | Beverages | 61 | 35 | 22 | 2.5 | 266 |  | OK | — | — |  |  |  |
| 35 | 317200 | April Bath and Shower Bath Puff with Wooden Hand | DOLLAR TREE | Shaving & Bath Accesso | 35 |  | 20 | 2.3 | 107 |  | OK | 1.57 | 31% |  |  |  |
| 36 | 10382 | Huggies Baby Wipes Natural Care | SAMS CLUB | Diapers & Wipes | 6 |  | 20 | 2.3 | 18 | 24 | URGENT | 1.93 | 15% | 10 | 19.30 |  |
| 37 | 10748 | Sparkling Ice LIFE SAVERS Variety Pack, 17 fl. o | SAMS CLUB | Beverages | 4 |  | 20 | 2.3 | 12 | 26 | URGENT | 0.93 | 19% | 10 | 9.30 |  |
| 38 | 10349 | Disposable Food Gloves, 500 ct. | SAMS CLUB | Kitchen, Paper & Dispo | 5 |  | 19 | 2.2 | 16 | 24 | URGENT | 3.75 | 18% | 18 | 67.50 |  |
| 39 | 333751 | Swan Spring Mint Antiseptic Mouth Rinse, 16.9-oz | DOLLAR TREE | Floss & Oral Accessori | 7 | 120 | 19 | 2.2 | 408 |  | OK | 1.57 | 31% |  |  |  |
| 40 | 10204 | Dove Beauty Bar Soap, Original White, 3.75 oz. | SAMS CLUB | Soap & Hand Wash | 9 |  | 19 | 2.2 | 29 | 20 | URGENT | 1.45 | 9% | 5 | 7.25 | landed margin 9%: reprice |
| 41 | 10007 | Arizona mucho Mango Juice 591ML 20 FL OZ | SAMS CLUB | Beverages | 0 |  | 19 | 3.1 | 0 | 41 | URGENT | 0.77 | 33% |  |  | 120 AriZona bottles on SELETAR, flavour unknown |
| 42 | 10006 | DOVE MEN ANTIPERSPIRANT | SAMS CLUB | Deodorants & Body Spra | 0 |  | 18 | 3.1 | 0 | 41 | URGENT | 5.78 | -2% |  |  | landed cost 254 > price 250 MRU: fix cost/price before reord |
| 43 | 358533 | PROSILK ESSENTIAL OIL INFUSED 2N1 ALOE VERA  PRO | DOLLAR TREE | Shampoo & Conditioner | 29 |  | 18 | 2.1 | 98 |  | OK | 1.57 | 31% |  |  |  |
| 44 | 333613 | ANTACID CALCIUM CARBONATE 55 CHEW TABLETS 500G | DOLLAR TREE | Digestive Health | 2 |  | 18 | 2.1 | 7 | 25 | URGENT | 1.57 | 31% | 12 | 18.84 |  |
| 45 | 420561 | Crest Scope Original Mouthwash 250ML Blue | DOLLAR TREE | Mouthwash & Breath | 25 |  | 18 | 2.1 | 85 | 2 | MEDIUM | 1.57 | 31% | 12 | 18.84 |  |
| 46 | 260709 | Palmer's Coconut Oil Formula Lip Balm | DOLLAR TREE | Face Creams & Cleanser | 27 | 36 | 16 | 1.8 | 240 |  | OK | 1.57 | 31% |  |  |  |
| 47 | 325981 | XtraCare Antibacterial Hand Sanitizer, 8 FL OZ 2 | DOLLAR TREE | Soap & Hand Wash | 34 |  | 15 | 1.7 | 138 |  | OK | 1.57 | 31% |  |  |  |
| 48 | 10071 | AriZona Fruit Punch Juice 591ML 20 FL OZ | SAMS CLUB | Beverages | 0 |  | 15 | 2.1 | 0 | 27 | URGENT | 0.73 | 35% |  |  | 120 AriZona bottles on SELETAR, flavour unknown |
| 49 | 10042 | Bathtissue Premium 2-Ply Toilet Paper 9 rolls, 2 | SAMS CLUB | Kitchen, Paper & Dispo | 125 |  | 14 | 1.6 | 545 |  | OK | 6.15 | 10% |  |  | landed margin 10%: reprice |
| 50 | 10140 | Secret Invisible Antiperspirant and Deodorant Po | SAMS CLUB | Deodorants & Body Spra | 1 |  | 14 | 1.6 | 4 | 20 | URGENT | 3.38 | 26% | 7 | 23.66 |  |
| 51 | 333831 | People's Choice Melatonin Dietary Supplement Tab | DOLLAR TREE | Vitamins & Supplements | 24 |  | 14 | 1.6 | 105 |  | OK | 1.57 | 31% |  |  |  |
| 52 | 10011 | EQUAL Original سعرات حرارية، 100 قطعة | — | Cooking Essentials & S | 0 |  | 14 | 1.7 | 0 | 22 | URGENT | 1.50 | 34% | 7 | 10.50 |  |
| 53 | 10233 | Advil Liqui-Gels Pain/Fever Solubilized Ibuprofe | AMAZON US | Pain & Fever Relief | 146 |  | 14 | 1.6 | 636 |  | OK | 0.40 | 12% |  |  | landed margin 12%: reprice |
| 54 | 10021 | Dove BODY WASH DEEP MOISTURE 905 ML | SAMS CLUB | Shaving & Bath Accesso | 15 |  | 13 | 1.5 | 70 | 5 | MEDIUM | 9.68 | -6% |  |  | landed cost 426 > price 400 MRU: fix cost/price before reord |
| 55 | 10051 | Irish Spring Body Wash for Men, Original Clean,  | — | Shaving & Bath Accesso | 39 |  | 13 | 1.5 | 183 |  | OK | 6.85 | 25% |  |  |  |
| 56 | 10158 | Degree Men Dry Protection Antiperspirant Cool Ru | — | Deodorants & Body Spra | 0 |  | 13 | 2.2 | 0 | 30 | URGENT | 3.25 | 28% | 9 | 29.25 |  |
| 57 | 10022 | Gillette Cool Wave Clear Gel Men's Antiperspiran | SAMS CLUB | Deodorants & Body Spra | 0 |  | 13 | 2.2 | 0 | 30 | URGENT | 4.25 | 6% | 5 | 21.25 | landed margin 6%: reprice |
| 58 | 319863 | Swan 70% Isopropyl Alcohol, 16-oz. 473 ML | DOLLAR TREE | First Aid & Antiseptic | 8 |  | 13 | 1.5 | 38 | 12 | URGENT | 1.57 | 31% | 12 | 18.84 |  |
| 59 | 10141 | Olay Ultra Moisture Renewal Blend Body Wash 1.03 | SAMS CLUB | Body Wash & Shower Gel | 0 |  | 12 | 1.6 | 0 | 22 | URGENT | 10.00 | 12% | 4 | 40.00 | landed margin 12%: reprice |
| 60 | 10776 | Listerine Pocket Paks Breath Strips, Cool Mint,  | AMAZON US | Mouthwash & Breath | 6 |  | 12 | 1.4 | 30 | 12 | URGENT | 6.72 | 26% | 12 | 80.64 |  |
| 61 | 10336 | Colgate total whitennig 6oz | SAMS CLUB | Toothpaste | 0 |  | 12 | 2.1 | 0 | 27 | URGENT | 4.00 | 12% | 5 | 20.00 | landed margin 12%: reprice |
| 62 | 403981 | COLGATE ANTICAVITY TOOTHPASTE FOR SENSITIVE TEET | DOLLAR TREE | Toothpaste | 12 |  | 12 | 1.4 | 61 | 6 | HIGH | 1.57 | 31% | 12 | 18.84 |  |
| 63 | 358531 | PROSILK SHAMPOO SHEA BUTTER AND COCONUT 32FLOZ 9 | DOLLAR TREE | Shampoo & Conditioner | 1 |  | 12 | 1.4 | 5 | 17 | URGENT | 1.57 | 31% | 12 | 18.84 |  |
| 64 | 388718 | Delta Home Hand Soap WATER MELON BASIL 16OOZ 473 | DOLLAR TREE | Soap & Hand Wash | 4 |  | 12 | 1.4 | 20 | 14 | URGENT | 1.57 | 31% | 12 | 18.84 |  |
| 65 | 114901 | Advil 200-mg. Ibuprofen Tablets, 6-ct. Boxes | DOLLAR TREE | First Aid & Antiseptic | 11 |  | 12 | 1.4 | 56 | 7 | HIGH | 1.57 | 31% | 12 | 18.84 |  |
| 66 | 10263 | CARESS  soap DAILY SILK | — | Soap & Hand Wash | 125 |  | 12 | 1.4 | 635 |  | OK | 0.90 | 21% |  |  |  |
| 67 | 10778 | Equate 3% Hydrogen Peroxide, 32 fl oz 946ml | Walmart | First Aid & Antiseptic | 13 |  | 11 | 1.3 | 72 | 4 | MEDIUM | 1.25 | 45% | 4 | 5.00 |  |
| 68 | 10153 | Dove Beauty Bar Soap Cool Moisture, 3.75 oz | SAMS CLUB | Soap & Hand Wash | 27 |  | 11 | 1.3 | 150 |  | OK | 1.45 | 9% |  |  | landed margin 9%: reprice |
| 69 | 937534 | Halls Honey-Lemon Menthol Cough & Through Relief | DOLLAR TREE | First Aid & Antiseptic | 94 |  | 10 | 1.1 | 573 |  | OK | 1.57 | 31% |  |  |  |
| 70 | 331065 | Old Spice Pure Sport High Endurance Anti-Perspir | DOLLAR TREE | Deodorants & Body Spra | 4 | 48 | 10 | 1.1 | 317 |  | OK | 1.57 | 31% |  |  |  |
| 71 | 10162 | Dove Beauty Bar Soap, Sensitive Skin, 3.75 oz | — | Soap & Hand Wash | 81 |  | 10 | 1.1 | 494 |  | OK | 1.47 | 8% |  |  | landed margin 8%: reprice |
| 72 | 10597 | Crest Scope One 4-Pack of Clear Mint Antibacteri | Burlington | Mouthwash & Breath | 0 |  | 9 | 1.5 | 0 | 21 | URGENT | 7.50 | 18% | 14 | 105.00 |  |
| 73 | 10595 | Crest Scope One 4-Pack of PEPPERMint Breath Mist | Burlington | Mouthwash & Breath | 0 |  | 9 | 1.5 | 0 | 21 | URGENT | 7.50 | 18% | 14 | 105.00 |  |
| 74 | 166213 | Halls IMMUNE SYSTEM Defense Vitamin C Drops, 14- | DOLLAR TREE | Cold, Cough & Allergy | 3 |  | 9 | 1.0 | 20 | 11 | URGENT | 1.57 | 31% | 12 | 18.84 |  |
| 75 | 125260 | Coralite Pain Relief Patches, 20-ct. Packs | DOLLAR TREE | First Aid & Antiseptic | 3 | 48 | 9 | 1.0 | 346 |  | OK | 1.57 | 31% |  |  |  |
| 76 | 357951 | Power Stick Cool Blast Body Spray, 3.5 oz. | DOLLAR TREE | Deodorants & Body Spra | 10 |  | 9 | 1.0 | 68 | 4 | HIGH | 1.57 | 31% | 12 | 18.84 |  |
| 77 | 10290 | MeiJei Pure Hand Cream | AMAZON US | Body Lotions & Creams | 236 |  | 9 | 1.0 | 1600 |  | OK | 1.75 | 23% |  |  |  |
| 78 | 10532 | Crest Scope One 4-Pack of CINNAMINT Breath Mist  | Burlington | Mouthwash & Breath | 0 |  | 8 | 1.4 | 0 | 18 | URGENT | 7.50 | 18% | 6 | 45.00 |  |
| 79 | 102486 | Arm & Hammer Baking Soda,  453 g 1 Pound | DOLLAR TREE | Cooking Essentials & S | 83 |  | 8 | 0.9 | 633 |  | OK | 1.88 | 45% |  |  |  |
| 80 | 333838 | People's Choice Biotin Dietary Supplement Tablet | DOLLAR TREE | Vitamins & Supplements | 30 | 36 | 8 | 0.9 | 503 |  | OK | 1.57 | 31% |  |  |  |
| 81 | 10159 | Hometex Cotton Lightweight Hand Towels 41cmX69cm | SAMS CLUB | Kitchen, Paper & Dispo | 15 |  | 8 | 0.9 | 114 |  | OK | 2.10 | 8% |  |  | landed margin 8%: reprice |
| 82 | 382593 | Luminant Soft-Bristles Toothbrushes for Kids, 3- | DOLLAR TREE | Toothbrushes | 115 |  | 8 | 0.9 | 877 |  | OK | 1.57 | 31% |  |  |  |
| 83 | 10165 | FIREFLY 3 PK TOOTHBRUSHES GARFIELD | — | Toothbrushes | 0 |  | 8 | 1.2 | 0 | 17 | URGENT | 1.57 | 31% | 5 | 7.85 |  |
| 84 | 10562 | Olay body science beauty bar b3+ | — | Shaving & Bath Accesso | 33 |  | 8 | 0.9 | 252 |  | OK | 1.25 | 21% |  |  |  |
| 85 | 10174 | One A Day Men's Multivitamin, Supplement Tablet  | — | Vitamins & Supplements | 0 |  | 7 | 1.2 | 0 | 16 | URGENT | 14.93 | 34% | 10 | 149.30 |  |
| 86 | 10439 | EQUAL100 ct Calorie Sweetener Tablets, 100 ct | SAMS CLUB | Cooking Essentials & S | 167 |  | 7 | 0.8 | 1455 |  | OK | 3.05 | 10% |  |  | landed margin 10%: reprice |
| 87 | 937533 | Halls Relief Menthol Cherry Cough Drops, 14-ct.  | DOLLAR TREE | First Aid & Antiseptic | 5 | 96 | 7 | 0.8 | 880 |  | OK | 1.57 | 31% |  |  |  |
| 88 | 357955 | Power Stick Soft Floral Body Spray for Her, 3.5  | DOLLAR TREE | Deodorants & Body Spra | 22 |  | 7 | 0.8 | 192 |  | OK | 1.57 | 31% |  |  |  |
| 89 | 207665 | April Bath And Shower Natural Bath Sponges | DOLLAR TREE | Shaving & Bath Accesso | 0 |  | 7 | 1.1 | 0 | 15 | URGENT | 1.57 | 31% | 12 | 18.84 |  |
| 90 | 346249 | CORALITE DELUXE PLASTIC BANDAGE 110 ASSORTED SIZ | DOLLAR TREE | First Aid & Antiseptic | 11 |  | 7 | 0.8 | 96 |  | OK | 1.57 | 31% |  |  |  |
| 91 | 10254 | Pepto Bilmol | AAA WHOLESALE | Digestive Health | 0 |  | 7 | 1.1 | 0 | 15 | URGENT | — | — |  |  | no cost in Loyverse: cannot budget |
| 92 | 379595 | Power Stick Brazilian Mist Body Spray for Her, 3 | DOLLAR TREE | Deodorants & Body Spra | 2 |  | 7 | 0.8 | 17 | 9 | URGENT | 1.57 | 31% | 12 | 18.84 |  |
| 93 | 10536 | Vaseline Lip Original | — | Shaving & Bath Accesso | 48 |  | 7 | 0.8 | 418 |  | OK | 1.62 | 11% |  |  | landed margin 11%: reprice |
| 94 | 10243 | AriZona Watermelon Juice 591ML 20 FL OZ | SAMS CLUB | Beverages | 0 |  | 7 | 1.2 | 0 | 16 | URGENT | 0.90 | 21% |  |  | 120 AriZona bottles on SELETAR, flavour unknown |
| 95 | 10173 | Advil Pain Reliever and Fever Reducer,  (Pack of | AMAZON US | Pain & Fever Relief | 66 |  | 7 | 0.8 | 575 |  | OK | 0.25 | 45% |  |  |  |
| 96 | 10325 | Dove Men Care Body and Face Wash Extra Fresh 887 | SAMS CLUB | Body Wash & Shower Gel | 4 |  | 6 | 0.7 | 41 | 5 | URGENT | 10.00 | 27% | 3 | 30.00 |  |
| 97 | 10333 | Shampoo Shea Moisture Mango & carrot Kids | — | Baby Care | 2 |  | 6 | 0.7 | 20 | 7 | URGENT | — | — |  |  | no cost in Loyverse: cannot budget |
| 98 | 403396 | Seven Brands Bath Bamboo Charcoal-Infused Toothb | DOLLAR TREE | Toothbrushes | 45 |  | 6 | 0.7 | 458 |  | OK | 8.69 | -91% |  |  | landed cost 382 > price 200 MRU: fix cost/price before reord |
| 99 | 10756 | Great Value Creamy Peanut Butter, 454gr 1LB | Walmart | Breakfast & Pantry | 7 |  | 6 | 0.7 | 71 | 2 | MEDIUM | 2.48 | 27% | 2 | 4.96 |  |
| 100 | 358540 | PROSILK CONDITIONER SHEA BUTTER AND COCONUT 32FL | DOLLAR TREE | Shampoo & Conditioner | 0 |  | 6 | 1.0 | 0 | 14 | URGENT | 1.57 | 31% | 12 | 18.84 |  |

Lines outside the Top 100 that are funded because they are urgent and sold at a meaningful rate before running out:

| SKU | Product | Supplier | Stock | Sold 60 d | Sold since May | Per wk | Need | Priority | Cost USD | Buy | USD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10347 | Crest Scope One 4-Pack of Original Mint Breath M | Burlington | 0 | 0 | 36 | 3.0 | 39 | URGENT | 7.50 | 12 | 90.00 |
| 240096 | Colgate Baking Soda and Peroxide Whitening Tooth | DOLLAR TREE | 0 | 0 | 37 | 3.1 | 40 | URGENT | 1.57 | 24 | 37.68 |
| 10614 | GRIFFIN 60W CAR CHARGER WITH DUAL USB-C PORTS | Burlington | 0 | 3 | 4 | 0.5 | 7 | URGENT | 10.00 | 3 | 30.00 |
| 10212 | Degree for Men Advanced Protection Antiperspiran | SAMS CLUB | 0 | 0 | 17 | 1.4 | 19 | URGENT | 3.75 | 6 | 22.50 |
| 10000 | AXE Phoenix Body Wash for Men with Pump 828ML 28 | SAMS CLUB | 0 | 3 | 7 | 0.5 | 7 | URGENT | 7.00 | 3 | 21.00 |
| 425723 | SMYL CHARCOAL ECO FLOSSER 50CT | DOLLAR TREE | 0 | 0 | 24 | 2.0 | 26 | URGENT | 1.68 | 12 | 20.16 |
| 358543 | PROSILK CONDITIONER MOROCCAN COCONUT 32FLOZ 946M | DOLLAR TREE | 1 | 5 | 5 | 0.6 | 7 | URGENT | 1.57 | 12 | 18.84 |
| 10586 | Xtracare Antibacterial Hand Sanitizer Lavend Sce | DOLLAR TREE | 2 | 6 | 9 | 0.7 | 7 | URGENT | 1.57 | 12 | 18.84 |
| 10435 | Swan MULTI-ACTION Mouthwash, Tasty Mint 16.9-oz. | DOLLAR TREE | 0 | 0 | 6 | 0.5 | 7 | URGENT | 1.57 | 12 | 18.84 |
| 334185 | April Bath & Shower Coconut Infused Exfoliating  | DOLLAR TREE | 0 | 0 | 8 | 0.7 | 9 | URGENT | 1.57 | 12 | 18.84 |
| 251850 | Assured Disposable 5-Blade Razors, 3-pc Pack | DOLLAR TREE | 0 | 0 | 7 | 0.6 | 8 | URGENT | 1.57 | 12 | 18.84 |
| 333752 | Swan Ice Mint Antiseptic Mouth Rinse, 16.9-oz. B | DOLLAR TREE | 0 | 0 | 24 | 2.0 | 26 | URGENT | 1.57 | 12 | 18.84 |
| 10598 | Oral-B Cavity Defense 4 pack Tootbruches with Ch | Burlington | 1 | 5 | 16 | 0.6 | 7 | URGENT | 5.00 | 3 | 15.00 |
| 10640 | Bragg Organic Raw Unfiltered Apple Cider Vinegar | — | 0 | 4 | 6 | 0.5 | 7 | URGENT | 12.50 | 1 | 12.50 |
| 10029 | Commercial Bath Towels, White, 137cmX71cm (28" x | SAMS CLUB | 0 | 4 | 16 | 0.7 | 9 | URGENT | 4.45 | 2 | 8.90 |
| 10740 | Smart Care Hand Sanitizer Mistletoe 1.35 fl oz 4 | Burlington | 0 | 5 | 14 | 0.6 | 9 | URGENT | 2.88 | 3 | 8.64 |
| 10167 | FIREFLY 3 PK TOOTHBRUSHES MARVEL AVENGERS | — | 0 | 4 | 4 | 0.7 | 9 | URGENT | 1.57 | 3 | 4.71 |
| 10229 | SNICKERS 50g | AAA WHOLESALE | 0 | 0 | 12 | 1.0 | 13 | URGENT | 0.50 | 4 | 2.00 |
| 10237 | Sinkist orange | — | 0 | 0 | 8 | 0.7 | 9 | URGENT | 0.60 | 3 | 1.80 |
| 10147 | FIREFLY 3 PK TOOTHBRUSHES MY LITTLE PONY | — | 7 | 5 | 5 | 0.6 | 1 | MEDIUM | 1.57 | 1 | 1.57 |
| 10060 | SUMTHIN' SWEET APPLE FRUIT SLICE POPS | AAA WHOLESALE | 0 | 0 | 7 | 0.6 | 8 | URGENT | 0.17 | 8 | 1.36 |

## 12. Budget allocation

| Block | Lines | Units | USD | Share |
|---|---|---|---|---|
| Existing lines (section 11) | 69 | 1,536 | 2,889.76 | 72% |
| Owner priority list (section 15) | 22 | 159 | 694.97 | 17% |
| Picture products not otherwise funded (section 14) | 12 | 77 | 414.73 | 10% |
| Total |  |  | 3,999.46 | 100% |

By supplier (existing lines):

| Supplier | Lines | Units | USD |
|---|---|---|---|
| SAMS CLUB | 21 | 783 | 1,216.29 |
| DOLLAR TREE | 26 | 610 | 959.02 |
| Burlington | 7 | 55 | 398.64 |
| Unassigned (supplier to be chosen) | 9 | 52 | 220.47 |
| AMAZON US | 2 | 18 | 82.02 |
| Walmart | 2 | 6 | 9.96 |
| AAA WHOLESALE | 2 | 12 | 3.36 |

By category (existing lines):

| Category | Lines | Units | USD |
|---|---|---|---|
| Oral Care | 22 | 713 | 1,810.11 |
| Body & Bath | 16 | 220 | 474.37 |
| Health & Pharmacy | 8 | 77 | 257.14 |
| Food & Beverages | 15 | 433 | 128.24 |
| Hair Care | 4 | 60 | 94.20 |
| Home & Household | 2 | 20 | 76.40 |
| Phone & Electronics | 1 | 3 | 30.00 |
| Baby & Kids | 1 | 10 | 19.30 |

By priority (existing lines):

| Priority | Lines | Units | USD |
|---|---|---|---|
| URGENT | 57 | 1,235 | 2,368.40 |
| HIGH | 8 | 282 | 490.99 |
| MEDIUM | 4 | 19 | 30.37 |

The allocation is deliberately wide: 69 lines rather than the 35 of the provisional list, because shelf completeness for the website was the stated objective and because the two Colgate lines no longer need 1,260 USD between them. If the budget must be cut, cut from the bottom of section 15 (sports nutrition, perfume, mass gainer, 145 USD) and from the one-slice lines marked "reprice" in section 11 before touching any URGENT Dollar Tree or Burlington line.

## 13. Supplier shopping lists

Each list is in descending order of value. Quantities are units as sold in the store; convert to packs at the shelf (Sam's 5-pack toothpaste, Dollar Tree case of 12 or 24, Burlington single units). Lines from the envelope (sections 14 and 15) are appended to the relevant supplier.

### SAMS CLUB — 21 lines, 783 units, 1,216.29 USD

| SKU | Product | Buy | Unit cost USD | Line USD | Priority | Note |
|---|---|---|---|---|---|---|
| 10005 | COLGATE ANTICAVITY TOOTHPASTE 226 GR | 226 | 2.25 | 508.50 | URGENT |  |
| 10043 | Colgate MaxFresh Toothpaste Mini Breath Strips, Cool Mi | 91 | 3.40 | 309.40 | HIGH | sold at cost at 150 MRU; buy ONLY if repriced to 2 |
| 10349 | Disposable Food Gloves, 500 ct. | 18 | 3.75 | 67.50 | URGENT |  |
| 10141 | Olay Ultra Moisture Renewal Blend Body Wash 1.03L 35 fl | 4 | 10.00 | 40.00 | URGENT | landed margin 12%: reprice |
| 10325 | Dove Men Care Body and Face Wash Extra Fresh 887 ML  30 | 3 | 10.00 | 30.00 | URGENT |  |
| 10157 | Crest Complete Scope Outlast Ultra Toothpaste 63 oz | 9 | 2.92 | 26.28 | URGENT | landed margin 14%: reprice |
| 10546 | SOUR PATCH KIDS and SWEDISH FISH CANDY, FUN SIZE | 214 | 0.12 | 25.68 | URGENT |  |
| 10140 | Secret Invisible Antiperspirant and Deodorant Powder Fr | 7 | 3.38 | 23.66 | URGENT |  |
| 10212 | Degree for Men Advanced Protection Antiperspirant, | 6 | 3.75 | 22.50 | URGENT |  |
| 10022 | Gillette Cool Wave Clear Gel Men's Antiperspirant | 5 | 4.25 | 21.25 | URGENT | landed margin 6%: reprice |
| 10750 | Lulu Plantain Variety Pack Chips, 1.4 oz | 40 | 0.53 | 21.20 | URGENT |  |
| 10000 | AXE Phoenix Body Wash for Men with Pump 828ML 28 floz | 3 | 7.00 | 21.00 | URGENT |  |
| 10336 | Colgate total whitennig 6oz | 5 | 4.00 | 20.00 | URGENT | landed margin 12%: reprice |
| 10382 | Huggies Baby Wipes Natural Care | 10 | 1.93 | 19.30 | URGENT |  |
| 10568 | BODYARMOR Sports Drink | 17 | 0.83 | 14.11 | URGENT |  |
| 10685 | Wise Chips Variety | 31 | 0.35 | 10.85 | HIGH |  |
| 10748 | Sparkling Ice LIFE SAVERS Variety Pack, 17 fl. oz 502ml | 10 | 0.93 | 9.30 | URGENT |  |
| 10029 | Commercial Bath Towels, White, 137cmX71cm (28" x 54") | 2 | 4.45 | 8.90 | URGENT | landed margin 2%: reprice |
| 10204 | Dove Beauty Bar Soap, Original White, 3.75 oz. | 5 | 1.45 | 7.25 | URGENT | landed margin 9%: reprice |
| 10245 | Poland Spring 100% Natural Spring Water  500ML 16.9 FL  | 23 | 0.23 | 5.29 | URGENT |  |
| 10431 | Kool-Aid Jammers | 54 | 0.08 | 4.32 | HIGH |  |

From the envelope (sections 14–15), 935.64 USD:

| SKU | Product | Buy | Unit cost USD | Line USD | Cost basis |
|---|---|---|---|---|---|
| 10046 | Quaker Old Fashioned Oats 10 lb | 4 | 9.97 | 39.88 | Loyverse cost |
| 10380 | Crest Pro-Health Advanced | 12 | 4.00 | 48.00 | Loyverse cost |
| (new) | Crest + Scope Whitening toothpaste (picture 2) | 10 | 3.40 | 34.00 | estimate: Sam's 5-pack ~17 USD |
| 10053 | Head & Shoulders 2-in-1 | 3 | 16.23 | 48.69 | Loyverse cost |
| 10044 | Crest 3D White (picture 1) | 12 | 4.00 | 48.00 | Loyverse cost |
| 10133 | Magnesium glycinate | 2 | 18.65 | 37.30 | Loyverse cost |
| (new) | Tums (bottle) | 2 | 14.00 | 28.00 | estimate: Sam's Tums Ultra 3x160 ct |
| 10493 | Creatine | 1 | 25.00 | 25.00 | estimate: Member's Mark creatine 1 kg |
| (new) | Medium toothbrush (multi-pack) | 6 | 6.00 | 36.00 | estimate: Colgate Extra Clean 6-pack |
| 10003 | TRESemmé | 2 | 14.65 | 29.30 | Loyverse cost |
| 10143 | Dove shampoo | 2 | 12.47 | 24.94 | Loyverse cost |
| (new) | Whey protein | 1 | 30.00 | 30.00 | estimate: 2 lb tub |
| 10518 | Vitamin D | 2 | 12.50 | 25.00 | Loyverse cost |
| 10348 | Cheez-It / Goldfish | 36 | 0.40 | 14.40 | estimate: Sam's 45-ct variety |
| (new) | Trident | 28 | 0.86 | 24.08 | estimate: Sam's 14-pack ~12 USD |
| (new) | Toilet odor eliminator | 2 | 15.00 | 30.00 | estimate: Poo-Pourri 2-pack |
| (new) | Vaseline 250 ml | 6 | 3.50 | 21.00 | estimate: Sam's/Walmart 250 ml |
| (new) | Dymatize Super Mass Gainer | 1 | 45.00 | 45.00 | estimate: 6 lb |
| (new) | Colgate Optic White Stain Fighter (picture 3) | 10 | 3.50 | 35.00 | estimate |
| 10131 | Omega-3 + D3 200 ct (picture 4) | 1 | 18.73 | 18.73 | Loyverse cost |
| 10463 | Colgate Zig Zag toothbrush (picture 15) | 12 | 1.25 | 15.00 | estimate |
| 10054 | Head & Shoulders Scalp Restore 1.15 L (set B image 1) | 3 | 17.48 | 52.44 | Loyverse cost |
| 10129 | Shea Moisture Curl Defining Trio (set B image 3); Loyve | 2 | 25.00 | 50.00 | estimate: Sam's Club trio |
| 10500 | Colgate Sparkling White 8 oz (set B images 5-6) | 12 | 5.75 | 69.00 | Loyverse cost |
| 10058 | Dove Men+Care 2-in-1 1.18 L (set B image 12) | 3 | 13.72 | 41.16 | Loyverse cost |
| 10534 | Dove Body Wash Refresh (set B image 13) | 4 | 8.43 | 33.72 | Loyverse cost |
| (new) | Member's Mark Disinfecting Wipes 4-pack (set B image 14 | 2 | 16.00 | 32.00 | estimate: Sam's Club 4 x 312 |

### DOLLAR TREE — 26 lines, 610 units, 959.02 USD

| SKU | Product | Buy | Unit cost USD | Line USD | Priority | Note |
|---|---|---|---|---|---|---|
| 203002 | Colgate 2-in-1 Whitening Toothpaste Gel and Mouthwash,  | 120 | 1.57 | 188.40 | URGENT |  |
| 367736 | Arm & Hammer Essentials Deodorant Towelettes, 30 ct | 72 | 1.57 | 113.04 | URGENT |  |
| 366190 | Grin Kiddo Berry Awesome Flossers, 40-ct. | 72 | 1.57 | 113.04 | URGENT |  |
| 395517 | Crest Scope Original Mouthwash 250ML | 36 | 1.57 | 56.52 | HIGH |  |
| 878616 | Lady Speed Stick Invisible Dry Shower Fresh Deodorant a | 34 | 1.57 | 53.38 | HIGH |  |
| 358527 | PROSILK SHAMPOO MOROCCAN COCONUT 32FLOZ 946ML | 24 | 1.57 | 37.68 | URGENT |  |
| 240096 | Colgate Baking Soda and Peroxide Whitening Toothpaste,  | 24 | 1.57 | 37.68 | URGENT |  |
| 425723 | SMYL CHARCOAL ECO FLOSSER 50CT | 12 | 1.68 | 20.16 | URGENT |  |
| 403981 | COLGATE ANTICAVITY TOOTHPASTE FOR SENSITIVE TEETH 170GR | 12 | 1.57 | 18.84 | HIGH |  |
| 166213 | Halls IMMUNE SYSTEM Defense Vitamin C Drops, 14-ct. Pac | 12 | 1.57 | 18.84 | URGENT |  |
| 358540 | PROSILK CONDITIONER SHEA BUTTER AND COCONUT 32FLOZ 946M | 12 | 1.57 | 18.84 | URGENT |  |
| 358543 | PROSILK CONDITIONER MOROCCAN COCONUT 32FLOZ 946ML | 12 | 1.57 | 18.84 | URGENT |  |
| 358531 | PROSILK SHAMPOO SHEA BUTTER AND COCONUT 32FLOZ 946ML | 12 | 1.57 | 18.84 | URGENT |  |
| 333613 | ANTACID CALCIUM CARBONATE 55 CHEW TABLETS 500G | 12 | 1.57 | 18.84 | URGENT |  |
| 388718 | Delta Home Hand Soap WATER MELON BASIL 16OOZ 473ml | 12 | 1.57 | 18.84 | URGENT |  |
| 420561 | Crest Scope Original Mouthwash 250ML Blue | 12 | 1.57 | 18.84 | MEDIUM |  |
| 319863 | Swan 70% Isopropyl Alcohol, 16-oz. 473 ML | 12 | 1.57 | 18.84 | URGENT |  |
| 10586 | Xtracare Antibacterial Hand Sanitizer Lavend Scented, 2 | 12 | 1.57 | 18.84 | URGENT |  |
| 10435 | Swan MULTI-ACTION Mouthwash, Tasty Mint 16.9-oz. Bottle | 12 | 1.57 | 18.84 | URGENT |  |
| 379595 | Power Stick Brazilian Mist Body Spray for Her, 3.5 oz. | 12 | 1.57 | 18.84 | URGENT |  |
| 334185 | April Bath & Shower Coconut Infused Exfoliating Bath Mi | 12 | 1.57 | 18.84 | URGENT |  |
| 114901 | Advil 200-mg. Ibuprofen Tablets, 6-ct. Boxes | 12 | 1.57 | 18.84 | HIGH |  |
| 357951 | Power Stick Cool Blast Body Spray, 3.5 oz. | 12 | 1.57 | 18.84 | HIGH |  |
| 251850 | Assured Disposable 5-Blade Razors, 3-pc Pack | 12 | 1.57 | 18.84 | URGENT |  |
| 333752 | Swan Ice Mint Antiseptic Mouth Rinse, 16.9-oz. Bottles | 12 | 1.57 | 18.84 | URGENT |  |
| 207665 | April Bath And Shower Natural Bath Sponges | 12 | 1.57 | 18.84 | URGENT |  |

From the envelope (sections 14–15), 75.36 USD:

| SKU | Product | Buy | Unit cost USD | Line USD | Cost basis |
|---|---|---|---|---|---|
| 392408 | Excedrin Extra Strength | 12 | 1.57 | 18.84 | Loyverse cost |
| (new) | Zinc | 12 | 1.57 | 18.84 | estimate: Dollar Tree People's Choice zinc |
| 10589 | Brush Buddies floss picks (picture 11) | 12 | 1.57 | 18.84 | Loyverse cost (Dollar Tree item) |
| 10491 | Bebe tongue scrapers (picture 12) | 12 | 1.57 | 18.84 | estimate: Dollar Tree |

### Burlington — 7 lines, 55 units, 398.64 USD

| SKU | Product | Buy | Unit cost USD | Line USD | Priority | Note |
|---|---|---|---|---|---|---|
| 10597 | Crest Scope One 4-Pack of Clear Mint Antibacterial Spra | 14 | 7.50 | 105.00 | URGENT |  |
| 10595 | Crest Scope One 4-Pack of PEPPERMint Breath Mist Sprays | 14 | 7.50 | 105.00 | URGENT |  |
| 10347 | Crest Scope One 4-Pack of Original Mint Breath Mist Spr | 12 | 7.50 | 90.00 | URGENT |  |
| 10532 | Crest Scope One 4-Pack of CINNAMINT Breath Mist Sprays  | 6 | 7.50 | 45.00 | URGENT |  |
| 10614 | GRIFFIN 60W CAR CHARGER WITH DUAL USB-C PORTS | 3 | 10.00 | 30.00 | URGENT |  |
| 10598 | Oral-B Cavity Defense 4 pack Tootbruches with Charcoal  | 3 | 5.00 | 15.00 | URGENT |  |
| 10740 | Smart Care Hand Sanitizer Mistletoe 1.35 fl oz 40ml | 3 | 2.88 | 8.64 | URGENT |  |

From the envelope (sections 14–15), 55.00 USD:

| SKU | Product | Buy | Unit cost USD | Line USD | Cost basis |
|---|---|---|---|---|---|
| (new) | Perfume | 1 | 25.00 | 25.00 | estimate (Burlington/Ross) |
| 10715 | Crest Pro-Health One 3-pack (set B image 16) | 4 | 7.50 | 30.00 | Loyverse cost |

### Unassigned (supplier to be chosen) — 9 lines, 52 units, 220.47 USD

| SKU | Product | Buy | Unit cost USD | Line USD | Priority | Note |
|---|---|---|---|---|---|---|
| 10174 | One A Day Men's Multivitamin, Supplement Tablet 200 cou | 10 | 14.93 | 149.30 | URGENT |  |
| 10158 | Degree Men Dry Protection Antiperspirant Cool Rush 2.7  | 9 | 3.25 | 29.25 | URGENT |  |
| 10640 | Bragg Organic Raw Unfiltered Apple Cider Vinegar 64 flo | 1 | 12.50 | 12.50 | URGENT | landed margin 8%: reprice |
| 10011 | EQUAL Original سعرات حرارية، 100 قطعة | 7 | 1.50 | 10.50 | URGENT |  |
| 10165 | FIREFLY 3 PK TOOTHBRUSHES GARFIELD | 5 | 1.57 | 7.85 | URGENT |  |
| 10167 | FIREFLY 3 PK TOOTHBRUSHES MARVEL AVENGERS | 3 | 1.57 | 4.71 | URGENT |  |
| 10287 | Hershey's  Chocolate candy Miniatures Zero Sugar 10gr | 13 | 0.23 | 2.99 | URGENT | landed margin 1%: reprice |
| 10237 | Sinkist orange | 3 | 0.60 | 1.80 | URGENT |  |
| 10147 | FIREFLY 3 PK TOOTHBRUSHES MY LITTLE PONY | 1 | 1.57 | 1.57 | MEDIUM |  |

### AMAZON US — 2 lines, 18 units, 82.02 USD

| SKU | Product | Buy | Unit cost USD | Line USD | Priority | Note |
|---|---|---|---|---|---|---|
| 10776 | Listerine Pocket Paks Breath Strips, Cool Mint, 24-Stri | 12 | 6.72 | 80.64 | URGENT |  |
| 10045 | Hershey's special Dark Chocolate Miniatures Zero Sugar1 | 6 | 0.23 | 1.38 | URGENT | landed margin 1%: reprice |

From the envelope (sections 14–15), 43.70 USD:

| SKU | Product | Buy | Unit cost USD | Line USD | Cost basis |
|---|---|---|---|---|---|
| 10293 | One A Day Women's | 2 | 21.85 | 43.70 | Loyverse cost |

### Walmart — 2 lines, 6 units, 9.96 USD

| SKU | Product | Buy | Unit cost USD | Line USD | Priority | Note |
|---|---|---|---|---|---|---|
| 10778 | Equate 3% Hydrogen Peroxide, 32 fl oz 946ml | 4 | 1.25 | 5.00 | MEDIUM |  |
| 10756 | Great Value Creamy Peanut Butter, 454gr 1LB | 2 | 2.48 | 4.96 | MEDIUM |  |

### AAA WHOLESALE — 2 lines, 12 units, 3.36 USD

| SKU | Product | Buy | Unit cost USD | Line USD | Priority | Note |
|---|---|---|---|---|---|---|
| 10229 | SNICKERS 50g | 4 | 0.50 | 2.00 | URGENT |  |
| 10060 | SUMTHIN' SWEET APPLE FRUIT SLICE POPS | 8 | 0.17 | 1.36 | URGENT |  |

The "Unassigned" block holds lines that sell but have no supplier in Loyverse (Degree Cool Rush, One A Day Men's, Firefly toothbrushes, Equal 100-ct, Sunkist, Hershey's zero sugar). Degree and One A Day are Sam's Club or Walmart lines; Firefly is Dollar Tree; Equal 100-ct is Sam's. Record the supplier at receipt.

## 14. The 16 picture products

| Picture | Product | Loyverse SKU | Stock | SELETAR | Sold 60 d | Sold since May | Priority | Buy (main list) | Recommendation |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Crest 3D White 3.3 oz | 10044 | 0 | 0 | 0 | 2 | URGENT |  | priority list: 12 funded from the envelope |
| 2 | Crest + Scope Whitening | none | — | — | — | — | new |  | priority list: 10 funded from the envelope (new SKU) |
| 3 | Colgate Optic White Stain Fighter 4.8 oz | none | — | — | — | — | new |  | new line: 10 funded from the envelope (est. 3.50 USD) |
| 4 | Member's Mark Omega-3 900 mg + D3, 200 ct (900 MRU) | 10131 | 1 | 0 | 0 | 0 | NONE |  | 1 in stock; 0 sold since May across three omega-3 SKUs: 1 unit only |
| 5 | Colgate Sparkling White Baking Soda 8 oz | 10500 | 0 | 0 | 0 | 0 | NONE |  | 0 sales of the 8 oz; buy the Dollar Tree 5 oz (240096) instead: 24 funded in main list |
| 6 | Colgate Total Whitening 6 oz 5-pack | 10336 | 0 | 0 | 12 | 31 | URGENT | 5 | main list |
| 7 | April Bath natural sponges (100 MRU) | 207665 | 0 | 0 | 7 | 14 | URGENT | 12 | main list |
| 8 | AriZona Fruit Punch (50 MRU) | 10071 | 0 | 0 | 15 | 29 | URGENT |  | on hold: 120 AriZona bottles on SELETAR, flavour unknown |
| 9 | AriZona Mucho Mango (50 MRU) | 10007 | 0 | 0 | 19 | 32 | URGENT |  | on hold: as above |
| 10 | Coca-Cola 355 ml (40 MRU) | 10240 | 0 | 175 | 50 | 57 | OK |  | 175 cans on SELETAR; do not buy |
| 11 | Brush Buddies floss picks 80 ct (100 MRU) | 10589 | 0 | 0 | 0 | 0 | NONE |  | new in Loyverse, 0 sales: 12 from the envelope |
| 12 | Bebe 2-pc tongue scrapers (300 MRU) | 10491 | 0 | 0 | 0 | 0 | NONE |  | no cost, 0 sales: 12 from the envelope (est. 1.57 USD) |
| 13 | Crest Complete Scope Outlast Ultra 6.3 oz (150 MRU) | 10157 | 8 | 0 | 39 | 107 | URGENT | 9 | main list |
| 14 | Member's Mark bath towels (200 MRU) | 10029 | 0 | 0 | 4 | 16 | URGENT | 2 | main list |
| 15 | Colgate Zig Zag toothbrush (100 MRU) | 10463 | 0 | 0 | 0 | 0 | NONE |  | no cost, 0 sales; generic "Colgate toothbrush" 10189 sold 12 since May: 12 from the envelope (est. 1.25 USD) |
| 16 | Degree Men Cool Rush 2.7 oz (200 MRU) | 10158 | 0 | 0 | 13 | 14 | URGENT | 9 | main list |

Eight of the sixteen pictures are existing lines with history. Six of those are funded in the main list (Colgate Total 5, sponges 12, Crest Outlast 9, bath towels 2, Degree Cool Rush 9, Colgate Baking Soda 5 oz 24 in place of the 8 oz). The three AriZona and Coca-Cola pictures are covered or on hold because of SELETAR. The five with no history (Optic White Stain Fighter, omega-3, floss picks, tongue scrapers, Zig Zag toothbrush) are funded from the picture envelope at 106.41 USD:

| SKU | Product | Buy | Unit USD | Line USD | Cost basis | Note |
|---|---|---|---|---|---|---|
| (new) | Colgate Optic White Stain Fighter (picture 3) | 10 | 3.50 | 35.00 | estimate |  |
| 10131 | Omega-3 + D3 200 ct (picture 4) | 1 | 18.73 | 18.73 | Loyverse cost | 900 mg Omega 3 from Fish Oil/ 50 mcg Vit |
| 10589 | Brush Buddies floss picks (picture 11) | 12 | 1.57 | 18.84 | Loyverse cost (Dollar Tree item) | Brush Buddies Floss Picks for Tight Teet |
| 10491 | Bebe tongue scrapers (picture 12) | 12 | 1.57 | 18.84 | estimate: Dollar Tree | Bebe 2PC Tongue Scrapers |
| 10463 | Colgate Zig Zag toothbrush (picture 15) | 12 | 1.25 | 15.00 | estimate | Colgate ZIG Zag deep clean between trrth |

**Second set of 16 screenshots (received 7 September; website listings marked with red crosses).** The owner has stated that every product shown is urgent and that the red crosses carry no meaning. Products are matched to Loyverse by name, size and price; where no SKU exists the line is flagged rather than guessed.

| Image | Product as shown | Loyverse SKU | Match | Stock | Sold 60 d | Sold since May | Recommendation |
|---|---|---|---|---|---|---|---|
| 1 | Head & Shoulders Anti-Dandruff Shampoo Scalp Restore 1.15 L (800 MRU); partial "CONDITIONER 1,500 MRU" above it | 10054 | matched by name and size | 3 | 0 | 0 | 3 in stock, 0 sold since May: 3 from the envelope. The conditioner at 1,500 MRU is cut off: SCREENSHOT PRODUCT — MATCH NOT CONFIRMED |
| 2 | Pantene Pro-V Ultimate Care 3-in-1 Shampoo 1.13 L (600 MRU) | 10056 | matched by name and size | 7 | 3 | 3 | 7 in stock, 3 sold in 60 days (about 5 months of cover): not funded |
| 3 | Shea Moisture Coconut & Hibiscus Curl Defining Trio (1,800 MRU) | 10129 | matched by name; Loyverse price 1,550 vs website 1,800; Loyverse cost 130 MRU is a keying error | 1 | 1 | 1 | 1 in stock, 1 sold since May: 2 from the envelope at an estimated 25 USD |
| 4 | Shea Moisture Coconut & Hibiscus Curl Enhancing Smoothie 20 oz (1,000 MRU) | 10256 | matched by name and price; duplicate of 10127 (600 g, cost 799) | 7 | 0 | 0 | 7 in stock, 0 sold since May: not funded; merge 10256 and 10127 |
| 5 | Colgate Sparkling White Baking Soda Mint Zing 8 oz / 226 g | 10500 | matched by name and size | 0 | 0 | 0 | 0 in stock, 0 sales ever recorded: 12 from the envelope (5.75 USD) |
| 6 | Colgate Sparkling White (same image repeated) | 10500 | duplicate of image 5 | 0 | 0 | 0 | as image 5 |
| 7 | Colgate Total Whitening 5-pack | 10336 | matched by name | 0 | 12 | 31 | main list: 9 funded |
| 8 | Colgate Optic White Stain Fighter gel | none | SCREENSHOT PRODUCT — MATCH NOT CONFIRMED (no Loyverse SKU; 10335 "Optic White Platinum" is a different product) | — | — | — | new line: 10 from the envelope (est. 3.50 USD) |
| 9 | Crest + Scope Whitening, Minty Fresh Striped | none | SCREENSHOT PRODUCT — MATCH NOT CONFIRMED (no Loyverse SKU) | — | — | — | new line: 10 from the envelope (est. 3.40 USD); on the priority list |
| 10 | Crest 3D White 93 g | 10044 | matched by name | 0 | 0 | 2 | priority list: 12 from the envelope |
| 11 | Vehicle management screen: 2016 Toyota RAV4, VIN JTMRJREVXGD025715, lot 61744836, Savannah GA, Afimex Logistics | none | not a store product | — | — | — | Afimex Logistics vehicle record; excluded from the purchasing analysis |
| 12 | Dove Men+Care 2-in-1 Shampoo & Conditioner Fresh Clean 1.18 L (600 MRU) | 10058 | matched by name and size | 0 | 1 | 1 | 0 in stock, 1 sold since May, landed margin below zero at 600: 3 from the envelope; reprice to 750 |
| 13 | Dove Body Wash Refresh, cucumber & green tea (400 MRU) | 10534 | matched by name; duplicate of 10019 "Dove Body Wash Refreshing 905 ml" | 0 | 0 | 0 | 0 in stock, 7 percent landed margin: 4 from the envelope; merge with 10019 and reprice to 500 |
| 14 | Member's Mark Disinfecting Wipes 4 × 312 (600 MRU) | none | SCREENSHOT PRODUCT — MATCH NOT CONFIRMED (Loyverse has single 78-ct canisters 10076/10077/10031 at 200 MRU; no 4-pack SKU) | — | — | — | 2 packs from the envelope (est. 16 USD each). At 600 MRU the 4-pack sells below its 700 MRU landed cost: sell as four singles at 250 or reprice to 900 |
| 15 | Degree Men Dry Protection Cool Rush 2.7 oz (200 MRU) | 10158 | matched by name and size | 0 | 13 | 14 | main list: 9 funded |
| 16 | Crest Scope One 4-pack Peppermint breath mist (400 MRU) and Crest Pro-Health One 3-pack Clean Mint (400 MRU) | 10595 | both matched by name (10595, 10715) | 0 | 9 | 49 | Scope One Peppermint: 7 funded in the main list. Pro-Health One 10715: 0 in stock, 11 sold since May: 4 from the envelope |

Funded from the envelope for this set, 308.32 USD:

| SKU | Product | Buy | Unit USD | Line USD | Cost basis |
|---|---|---|---|---|---|
| 10054 | Head & Shoulders Scalp Restore 1.15 L (set B image 1) | 3 | 17.48 | 52.44 | Loyverse cost |
| 10129 | Shea Moisture Curl Defining Trio (set B image 3); Loyverse c | 2 | 25.00 | 50.00 | estimate: Sam's Club trio |
| 10500 | Colgate Sparkling White 8 oz (set B images 5-6) | 12 | 5.75 | 69.00 | Loyverse cost |
| 10058 | Dove Men+Care 2-in-1 1.18 L (set B image 12) | 3 | 13.72 | 41.16 | Loyverse cost |
| 10534 | Dove Body Wash Refresh (set B image 13) | 4 | 8.43 | 33.72 | Loyverse cost |
| (new) | Member's Mark Disinfecting Wipes 4-pack (set B image 14) | 2 | 16.00 | 32.00 | estimate: Sam's Club 4 x 312 |
| 10715 | Crest Pro-Health One 3-pack (set B image 16) | 4 | 7.50 | 30.00 | Loyverse cost |

Three of the sixteen are unmatched and flagged: the Colgate Optic White Stain Fighter and Crest + Scope tubes (no SKU exists; both are funded as new lines) and the Member's Mark disinfecting wipes 4-pack (only single canisters exist in Loyverse). Image 11 is a vehicle record from the Afimex Logistics system, not a store product. Two lines are not funded despite the owner's urgency because the stock on hand already exceeds demand: Pantene 3-in-1 (7 in stock, 3 sold in 60 days) and Shea Moisture Curl Smoothie (7 in stock, none sold since May); if the shelf count is wrong, both are Sam's Club lines at about 9 and 20 USD.

The red marks on the pictures were treated as carrying no meaning, per the owner's instruction. Two pictures deserve a warning: the omega-3 softgels exist under three SKUs (10131, 10548, 10630) with one unit in stock and zero sales since May, and the Colgate Sparkling White 8 oz (10500) has never sold while the Dollar Tree 5 oz sold 37 in May–June at a third of the cost.

## 15. Owner priority list

The list is taken in the order given. Where a Loyverse SKU exists its cost was used; estimates are marked and must be replaced with the shelf price at purchase. Total 694.97 USD for 159 units on 22 lines; Secret and Colgate Total are funded in the main list at no charge to the envelope.

| Priority item | Loyverse SKU | Stock | Sold 60 d | Sold since May | Buy | Unit USD | Line USD | Cost basis | Note |
|---|---|---|---|---|---|---|---|---|---|
| Quaker Old Fashioned Oats 10 lb | 10046 | 0 | 0 | 0 | 4 | 9.97 | 39.88 | Loyverse cost | 0 stock, no sales since May because never in stock; 600 MRU retail |
| Secret Invisible Powder Fresh | 10140 | 1 | 14 | 70 | — | 3.38 | — | Loyverse cost | funded in the main list (see Top 100); cost corrected to 135 MRU |
| Crest Pro-Health Advanced | 10380 | 0 | 0 | 0 | 12 | 4.00 | 48.00 | Loyverse cost | 0 stock, no sales since May (never in stock) |
| Crest + Scope Whitening toothpaste (picture 2) | (new) | — | — | — | 10 | 3.40 | 34.00 | estimate: Sam's 5-pack ~17 USD | new line; create SKU before receipt |
| Excedrin Extra Strength | 392408 | 0 | 0 | 3 | 12 | 1.57 | 18.84 | Loyverse cost | Dollar Tree 4-ct; 3 sold since May, stock 0 since 16 May |
| Colgate Total Whitening 6 oz | 10336 | 0 | 12 | 31 | — | 4.00 | — | Loyverse cost | funded in the main list (9) |
| Head & Shoulders 2-in-1 | 10053 | 0 | 1 | 1 | 3 | 16.23 | 48.69 | Loyverse cost | 1 sold since May; 3 units of 10054 Scalp Restore still in stock |
| Crest 3D White (picture 1) | 10044 | 0 | 0 | 2 | 12 | 4.00 | 48.00 | Loyverse cost | 2 sold since May, stock 0 since 6 Jul |
| Magnesium glycinate | 10133 | 0 | 0 | 0 | 2 | 18.65 | 37.30 | Loyverse cost | 0 sales; SKU 10099 carries a 9,894 MRU cost error |
| Tums (bottle) | (new) | — | — | — | 2 | 14.00 | 28.00 | estimate: Sam's Tums Ultra 3x160 ct | only the Dollar Tree 2-ct chewy bites exist in Loyverse (10487) |
| Creatine | 10493 | 0 | 0 | 0 | 1 | 25.00 | 25.00 | estimate: Member's Mark creatine 1 kg | no cost/price in Loyverse; 2,000+ MRU price point sells slowly (Orgain 1 sold) |
| One A Day Women's | 10293 | 0 | 0 | 0 | 2 | 21.85 | 43.70 | Loyverse cost | 0 sales; Men's (10174) sold 7 in Aug and is funded |
| Medium toothbrush (multi-pack) | (new) | — | — | — | 6 | 6.00 | 36.00 | estimate: Colgate Extra Clean 6-pack | new line; sell singles at 50 MRU |
| TRESemmé | 10003 | 0 | 0 | 0 | 2 | 14.65 | 29.30 | Loyverse cost | 0 sales since May |
| Zinc | (new) | — | — | — | 12 | 1.57 | 18.84 | estimate: Dollar Tree People's Choice zinc | Member's Mark C+zinc (10517) at 21 USD is too dear for the 100 MRU shelf |
| Dove shampoo | 10143 | 0 | 0 | 0 | 2 | 12.47 | 24.94 | Loyverse cost | 0 sales since May |
| Whey protein | (new) | — | — | — | 1 | 30.00 | 30.00 | estimate: 2 lb tub | no history; test with one unit |
| Vitamin D | 10518 | 0 | 0 | 0 | 2 | 12.50 | 25.00 | Loyverse cost | owner priority; note 21 Nature Made D3 (843231) and 10 People's Choice D3 in stock with 1  |
| Cheez-It / Goldfish | 10348 | 0 | 0 | 0 | 36 | 0.40 | 14.40 | estimate: Sam's 45-ct variety | Goldfish 36 ct already on SELETAR |
| Trident | (new) | — | — | — | 28 | 0.86 | 24.08 | estimate: Sam's 14-pack ~12 USD | 7 Trident SKUs exist with no cost and 0 stock |
| Toilet odor eliminator | (new) | — | — | — | 2 | 15.00 | 30.00 | estimate: Poo-Pourri 2-pack | new line |
| Vaseline 250 ml | (new) | — | — | — | 6 | 3.50 | 21.00 | estimate: Sam's/Walmart 250 ml | owner priority; new size, create SKU; 191 small jars (10178/10179) in stock, 0 sold in 60  |
| Perfume | (new) | — | — | — | 1 | 25.00 | 25.00 | estimate (Burlington/Ross) | new category with no data; one unit to test, choose a known brand |
| Dymatize Super Mass Gainer | (new) | — | — | — | 1 | 45.00 | 45.00 | estimate: 6 lb | no history; one unit |

Every item on the list is funded, as the owner confirmed on 7 September. Two of them are funded against stock that has not moved: vitamin D (21 Nature Made D3 and 10 People's Choice D3 in stock, one sold since May) and Vaseline (191 jars of the 50 ml jelly in stock across two SKUs, none sold in 60 days); both get token quantities so that the new size or brand can be tested without adding to the pile. Goldfish is covered by the 36-count already on SELETAR, so the Cheez-It line carries that entry. Eight of the existing SKUs on the list have zero sales since May because they have been out of stock the whole time (Quaker, Crest Pro-Health Advanced, magnesium, creatine, One A Day Women's, TRESemmé, Dove shampoo, Cheez-It), and Head & Shoulders 2-in-1 and Crest 3D White sold one and two; the quantities are therefore starter quantities, not forecasts. The 1,000-to-2,500 MRU price band (protein, creatine, mass gainer, One A Day, magnesium) has sold 9 units across all supplements in 60 days; that is why sports nutrition is funded at one unit each.

## 16. Products to stop buying, and lines to review before the next order

**Dead stock.** 193 lines with positive stock have not sold once since 4 May: 2,545 units, 401,299 MRU at cost (10,032.47 USD). None is funded. The 25 most valuable:

| SKU | Product | Supplier | Stock | Cost MRU | Value at cost MRU | In catalogue since |
|---|---|---|---|---|---|---|
| 10682 | SPANISH GARDEN BATANA OIL SHAMPOO & CADITIONER TRI | Burlington | 22 | 850 | 18,700 | 2026-03-01 |
| 10214 | 5W USA USB WALL CHARGER WITH FREE EUROPEAN ADAPTOR | — | 346 | 50 | 17,300 | 2024-12-23 |
| 10184 | Lupure naturals vitamin C | — | 15 | 1000 | 15,000 | 2024-11-29 |
| 10250 | SPANISH GARDEN AVOCADO OIL SHAMPOO & CADITIONER DU | Burlington | 20 | 650 | 13,000 | 2025-12-09 |
| 10593 | Hair Chemist Biotin Pro-Growth Shampoo 33.8 oz. 1L | Burlington | 34 | 350 | 11,900 | 2025-12-20 |
| 10600 | SPANISH GARDEN BRIGHTENING TUMERIC & GINGER BODY W | Burlington | 32 | 350 | 11,200 | 2025-12-27 |
| 10251 | AUSSIE AUSSIE MIRACLE CURLS KIT | — | 7 | 1600 | 11,200 | 2025-01-28 |
| 10731 | Belkin BoostCharge USB-A with Lighting Connector 4 | Ross | 26 | 400 | 10,400 | 2026-04-15 |
| 10629 | PHILIPS Sonicare ProtectiveClean 4300 2 PK WH+BL E | SAMS CLUB | 2 | 5000 | 10,000 | 2026-01-20 |
| 10079 | PHILIPS Sonicare ProtectiveClean 4300 2PK WHITE El | — | 2 | 5000 | 10,000 | 2024-09-25 |
| 10556 | Advil ibuprofen 24 tablets 200mg | — | 43 | 225 | 9,675 | 2025-10-27 |
| 10719 | Belkin USB 2.0 USB-A to USB-C Charge Cable, 6 Ft,  | Burlington | 29 | 300 | 8,700 | 2026-04-13 |
| 10692 | Belkin USB 2.0 USB-A to USB-C Charge Cable, 6 Ft,  | Ross | 29 | 300 | 8,700 | 2026-03-16 |
| 10620 | GRIFFIN 6 FT WHITE LIGHTENING TO USB A CHARGING CA | Burlington | 20 | 400 | 8,000 | 2026-01-05 |
| 10717 | SPANISH GARDEN HAIR LOSS SHAMPOO CONDITIONER GARLI | Burlington | 12 | 650 | 7,800 | 2026-04-13 |
| 10036 | Chef's Quality Pure Soybean Oil, 35lbs. 15.87kg | — | 4 | 1600 | 6,400 | 2024-09-07 |
| 10742 | Great Value 100% Arabica C Medium-Dark Roast Insta | Walmart | 12 | 526 | 6,312 | 2026-05-17 |
| 383315 | Fisher Nylon Braided Lightning Cable, White | DOLLAR TREE | 31 | 200 | 6,200 | 2026-04-06 |
| 10316 | Nivea Body Essentially Enriched Body Lotion 625 ML | SAMS CLUB | 18 | 320 | 5,760 | 2025-03-19 |
| 10275 | PANTENE PRO-VITAMIN ESSENCE 75ML | — | 6 | 950 | 5,700 | 2024-12-01 |
| 301700 | Dove Men Care Moisturizers, 2.53 oz | DOLLAR TREE | 85 | 63 | 5,355 | 2025-11-11 |
| 10592 | Hair Chemist Batana trio strengthen Shampoo, Condi | Burlington | 6 | 850 | 5,100 | 2026-07-04 |
| 10737 | SPANISH GARDEN STRENGTHENING BIOTIN SHAMPOO & CADI | Burlington | 6 | 850 | 5,100 | 2026-04-26 |
| 10364 | PARIS HILTON VELVET ROSE EXFOLIATING BODY WASH 33. | — | 14 | 350 | 4,900 | 2025-04-22 |
| 10634 | GRIFFIN 38W FAST WALL BLACK CHARGER | Burlington | 12 | 400 | 4,800 | 2026-02-06 |

**Overstock.** 137 store lines carry more than 180 days of cover at their current rate. The 25 largest by value:

| SKU | Product | Stock | Per week | Days cover | Value at cost MRU |
|---|---|---|---|---|---|
| 10042 | Bathtissue Premium 2-Ply Toilet Paper 9 rolls, 235 | 125 | 1.6 | 545 | 30,750 |
| 197201 | Via Natural 100% Natural Vitamin E Oil 1.5 Fl Oz t | 45 | 0.3 | 915 | 28,125 |
| 315028 | Colgate MaxFresh Toothpaste W/ Whitening & Breath  | 437 | 0.5 | 6,664 | 27,531 |
| 10439 | EQUAL100 ct Calorie Sweetener Tablets, 100 ct | 167 | 0.8 | 1,455 | 20,374 |
| 10290 | MeiJei Pure Hand Cream | 236 | 1.0 | 1,600 | 16,520 |
| 403396 | Seven Brands Bath Bamboo Charcoal-Infused Toothbru | 45 | 0.7 | 458 | 15,643 |
| 10172 | TYLENOL Extra Strength Pain Reliever & Fever Reduc | 1689 | 3.3 | 3,553 | 15,201 |
| 10004 | CREST KIDS TOOTHPASTE | 228 | 3.4 | 464 | 14,820 |
| 10211 | THICK&FULL BIOTIN&COLLAGEN SHAMPOO AND CONDITIONER | 19 | 0.1 | 1,159 | 14,421 |
| 10113 | Hair Chemist Jamaican Black Castor Shampoo 33.8 FL | 39 | 0.5 | 595 | 13,650 |
| 10314 | Hometex Cotton Lightweight Hand Towels 41cmX69cm ( | 151 | 0.1 | 9,211 | 12,684 |
| 10252 | Tylenol PM Extra Strength, Acetaminophen 500mg Pai | 638 | 4.0 | 1,112 | 11,484 |
| 10051 | Irish Spring Body Wash for Men, Original Clean, 88 | 39 | 1.5 | 183 | 10,686 |
| 10166 | Dove Men Care Bodyand Face Bar Soap Extra Fresh 37 | 190 | 3.2 | 414 | 10,450 |
| 10139 | BODYCo AUSTRALIA FIRM& RE COLLAGEN + HYAL. BODY WA | 29 | 0.1 | 1,769 | 10,150 |
| 396309 | Wizard AERO 2-in-1 Odor Eliminator + Air Freshener | 13 | 0.1 | 793 | 9,750 |
| 10017 | Crest Scope Outlast Mouthwash Fresh Mint 33.8 oz | 49 | 0.5 | 747 | 8,967 |
| 10353 | DE LA CRUZ Rosemary Oil  Moisturizer Blend 8 FLOZ  | 23 | 0.1 | 1,403 | 8,050 |
| 10490 | Children's Motrin Ibuprofen Oral Suspension | 15 | 0.1 | 915 | 7,500 |
| 382593 | Luminant Soft-Bristles Toothbrushes for Kids, 3-ct | 115 | 0.9 | 877 | 7,245 |
| 10114 | Hair Chemist Caffeine & Castor Shampoo 33.8 FL OZ  | 18 | 0.2 | 549 | 6,300 |
| 989848 | Tylenol Go Packs Extra-Strength Acetaminophen Capl | 99 | 0.2 | 3,020 | 6,237 |
| 333702 | LUMINANT UTRA SOFT 4 TOOTHBRUSHES W/ TRAVEL CAPS | 99 | 4.2 | 312 | 6,237 |
| 102486 | Arm & Hammer Baking Soda,  453 g 1 Pound | 83 | 0.9 | 633 | 6,225 |
| 937534 | Halls Honey-Lemon Menthol Cough & Through Relief D | 94 | 1.1 | 573 | 5,922 |

**Stop buying (category level).** Charging cables and chargers: 78 SKUs, 1,334 units in stock, 41 units sold in 60 days, 12 of the selling lines already out; the 998 chargers and adapters in stock are twelve years of demand at the current rate. Spanish Garden and Hair Chemist salon-size hair care: 22 sets and 61 shampoo SKUs at 300–850 MRU cost, 118,540 MRU of shampoo revenue in the window came mostly from the Dollar Tree ProSilk range at 63 MRU cost and from minoxidil, not from these. Makeup, face wipes and serums: 48 SKUs, 9 units sold. Philips Sonicare at 5,000 MRU cost and 5,000 MRU price: four units, zero margin, zero sales. Colgate MaxFresh 70.8 g (315028): 437 units, half a unit a week.

**Review before reordering.**

| SKU | Product | Issue |
|---|---|---|
| 10043 | Colgate MaxFresh 206 g | landed margin 0 percent at 150 MRU (cost 136 + 10 percent = 150); the #1 unit seller is sold at cost. Move to 200 MRU (landed margin 25 percent); funded at a half-order only |
| 778151 | Kirkland minoxidil 6-pack | Top revenue line (88,500 MRU in 60 days), 36 in stock (54 days), no cost recorded. Costco sells the 6-pack at roughly 45–50 USD, i.e. 1,800–2,000 MRU, against a 1,500 MRU retail price. Enter the true cost before reordering; if it is above 1,500 MRU the line is sold at a loss |
| 10999 | Organic coconut oil 1.66 L | 32 in stock (55 days), website price 500 MRU is below the 699 MRU cost while Loyverse sells at 800. Fix the website price, reorder on the next sailing |
| 10498 | Equal 500 packets | 56 in stock (37 days), 10.7 a week, no cost. Part of the Equal wholesale flow; enter cost and reorder with the next Equal purchase |
| 10006 | Dove Men antiperspirant | landed cost 254 above the 250 price. Funded 7 units only; reprice to 300 before they arrive |
| 10021 / 10019 / 10002 | Dove body wash 905 ml | landed cost 426 above the 400 price. Reprice to 500 or drop |
| 10059 | Colgate Optic White 360 toothbrush 8-pack | landed cost 825 above the 800 price; sells 0.7 a week. Reprice to 1,000 or drop |
| 10643 | Friskies Gravy Pleasers 55 oz | cost 29 MRU vs price 5 MRU on a pack that costs about 25 USD: both numbers are wrong. Not funded |
| 10287 / 10045 | Hershey's zero sugar miniatures | landed margin 1 percent at 10 MRU per piece; 54 + 23 sold. Reprice to 15 |
| 10580 | Febreze Gain heavy duty | cost 500 vs price 150: cost entered per case. Not funded |
| 10123 | Emergen-C | cost 888 vs price 500. Not funded |
| 197201 / 403396 / 396309 | Vitamin E oil, charcoal toothbrush, Wizard odor eliminator | cost above price; 45 / 45 / 13 in stock. Correct the cost, then decide whether the price can hold |

## 17. Category strategy

**Oral care is the store.** Toothpaste, mouthwash, toothbrushes and floss produced 173,318 MRU in the window, 29 percent of store revenue, from 75 SKUs, and the two Colgate tubes alone are 641 units. The category is where the customer already trusts the store, so it should be the first fully stocked shelf on the website: the four Crest Scope One sprays (Burlington, 400 MRU, 25 percent margin, 121 sold since May and all four at zero), Crest Outlast, Colgate Total, Colgate Baking Soda, Brush Buddies toothpaste, Grin Kiddo flossers, Swan rinses and the Dollar Tree toothbrushes. This purchase puts 1,337 USD, 59 percent of the existing-line budget, into that shelf. The pricing problem is also here: MaxFresh at 0 percent landed and Anticavity at 18 percent landed are the volume lines, and the freight on a 206 g tube is a larger share of cost than on a 400 MRU spray. Raise MaxFresh to 200 MRU (25 percent landed) and Anticavity to 150 MRU (34 percent); at those prices the two lines add roughly 13,500 MRU a month of gross profit at current volumes, nearly twice the monthly gross profit recorded by the entire Health & Pharmacy category (15,600 MRU over the 60-day window).

**Deodorants and body sprays are the fastest turning shelf after oral care and the emptiest.** 194 units from 13 lines, 44 percent availability, six selling lines at zero. The Dollar Tree lines (Arm & Hammer towelettes, Lady Speed Stick, Power Stick) sell at 37 percent margin on a 1.57 USD cost; the Sam's lines (Dove Men, Gillette, Degree, Secret) sell 1.5–3 a week at landed margins from below zero to 28 percent. Keep both tiers, but treat the Dollar Tree tier as the volume engine (Arm & Hammer and Lady Speed Stick at 7–8 a week; the Power Stick sprays at about 1) and reprice the Sam's tier to 300 MRU.

**Snacks and beverages are traffic, not margin.** 538 candy and snack units and 412 beverage units in the window at 10–50 MRU each; Sour Patch (231 units at 50 percent margin on a 0.12 USD cost) and Lulu plantain chips (86 units in six weeks from a new line) are the winners. SELETAR brings about 970 cans, pouches and bottles of soft drinks, most with no SKU yet; create them now, and read the beverage demand again in November before buying more. Do not buy more Fla-Vor-Ice (784 in stock) or Kool-Aid Jammers beyond the 32 funded.

**Health & Pharmacy is over-assorted and under-stocked where it matters.** 181 SKUs, 52 percent availability, 82 supplement SKUs of which 32 are in stock and 16 sold anything. The lines that sell are the Dollar Tree 100 MRU tier (antacid, melatonin, vitamin C, biotin, Advil 6-ct, Halls, Coralite) and the Amazon two-packs of Tylenol and Advil. The 1,000 MRU supplements sell one or two a month each. Stop adding supplement SKUs; fund the 100 MRU tier, which this purchase does.

**Hair care revenue is concentrated in two products.** Minoxidil (88,500 MRU) and the Dollar Tree ProSilk range (about 7,600 MRU from five SKUs at 63 MRU cost) are the hair care business. The Spanish Garden, Hair Chemist and Natural Wunderz salon lines (Burlington and Ross, 300–850 MRU cost) are about 70 percent of the dead-stock value in the category. Sell them down at a discount and do not repurchase.

**Home, baby, pet and electronics are service categories.** Keep the ten lines that turn (paper towels, bath tissue, gloves, Huggies wipes, hand towels, alcohol, peroxide, baking soda, hand sanitizer, air freshener), stop buying cables and chargers entirely until the 1,334 units in stock are below 300, and keep pet food off the list until the Friskies cost and price are corrected.

## 18. Website recommendations

The site carries 929 products in 9 categories and 41 subcategories, every one with a SKU, a price and a description, and its stock flags match Loyverse exactly. It generated three orders since May. The problems are availability and accuracy, not structure.

1. **Availability.** 430 products show "Out of Stock". Once SELETAR is received and the funded lines land on 19 October, 55 of those flip to in stock; that lifts availability from 54 to about 60 percent, and the next purchase should be sized to keep pushing the number up. Hide products that have not sold since May and are not being repurchased (section 16) instead of showing 193 permanently empty listings; a visitor who sees "Out of Stock" on half the catalogue does not come back.
2. **Prices.** 57 products show a different price online from the register. Correct the ten-fold keying errors first (Wise chips, Olay Rose Water bar, Delta Home soap, Power Flex, Nature Target collagen, Takis, Johnson's baby lotion, Ail Natural soap, Marine collagen), then align the rest. The coconut oil is listed below cost.
3. **Names.** Fix the typos listed in section 3 ("63 oz", "whitennig", "Bilmol", "Sinkist", "Tootbruches", "trrth", "Shampooand", "CADITIONER" on six Spanish Garden products, "uggies"). Search and Google indexing depend on the name. Use one naming pattern: brand, product, variant, size in metric and US units.
4. **Images.** 15 products have no image; four have only a parent category. Every funded line should have a picture before it is put on sale.
5. **Duplicates.** Merge the twin listings (two Crest Scope 250 ml mouthwashes, two Colgate MaxFresh sizes shown as separate products with different names, four Firefly toothbrush SKUs, three omega-3 SKUs, two Power Flex listings) or name them so the difference is obvious.
6. **Missing products.** Seventeen Loyverse items are not on the site, including Dove Beauty Bar Original (48 in stock, marked not available for sale) and Children's Motrin (15 in stock). Publish the ones with stock.
7. **Categories.** The website taxonomy is good; push it back into Loyverse. Loyverse categories currently hold expiry months. Move the expiry month into the item description or a custom field and set the Loyverse category to the website subcategory, so that the register and the site report the same way.
8. **Selling online.** With three web orders in four months, the site's job is to bring the customer to WhatsApp and the store. Put the WhatsApp Business number and the store address on every product page, and show the 20 best sellers of section 11 on the home page once they are back in stock.

## 19. Verification checklist and next steps

Before the purchase is placed:

1. Confirm the name, cut-off and ETA of the vessel after PITTSBURGH; the model assumes arrival about 19 October. If the PITTSBURGH warehouse can still take a few cartons, put the Colgate Anticavity (113 units, 254 USD) on it: it is the one line that will be empty before 19 October and cannot wait.
2. Walk the expiry list (`expiry-check-2026-09-07.md`, 107 lines). The two Colgate tags are confirmed stale; still pull and check the single-lot lines tagged 2025 (Snapple, Canada Dry, Scope Outlast mouthwash, Snickers Chunky, KitKat, Wrigley's, Benadryl) and correct the tags in Loyverse as lots are verified.
3. Confirm the AriZona flavours in the 5 Sam's cases on SELETAR; if none is Mucho Mango, add 35 Mucho Mango (about 27 USD) to the Sam's list.
4. Enter costs for minoxidil, Equal 500-ct, Dr Pepper, Alkaline water, Pepto Bismol, the Trident SKUs and the creatine; correct the per-case costs in section 3 item 6; correct the Secret cost to the Sam's price.
5. Create Loyverse SKUs for the SELETAR beverages (Pepsi, Poppi, Dr Pepper 35-pack, Goldfish, Dole, Takis, Skittles) and for the four new envelope lines (Crest + Scope, Optic White Stain Fighter, medium toothbrush multipack, odor eliminator) so nothing is received or sold as "Article".
6. Photograph the Burlington and Amazon lots on SELETAR against a list before they are unpacked, and receive them in Loyverse by purchase order.

After the purchase:

7. Reprice MaxFresh to 200 MRU, Anticavity to 150 MRU, Dove Men antiperspirant to 300 MRU, Dove body wash to 500 MRU, Hershey's miniatures to 15 MRU, and fix the 57 website price mismatches.
8. Retire the "Article" button on the register; require a search or scan.
9. Re-run `build_master.py`, `forecast.py` and `make_report.py` in the first week of October with receipts from 7 September, to size the purchase that lands about 16 November. The scripts take a read-only Loyverse token from the environment and write nothing to Loyverse or WooCommerce.

---

Generated 2026-09-07 08:56 UTC from 1466 receipts, 946 Loyverse items and 929 website products. Model files: `data/americas-stores/forecast.csv` (all lines), `envelope.json` (priority list and pictures), `master.csv` (raw join).
