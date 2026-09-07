# America's Stores — Provisional Purchasing Analysis (7 September 2026)

**Superseded on 7 September 2026 by `purchasing-report-2026-09-07.md`, built from live Loyverse and WooCommerce data. Kept for the record.**

**Status: PROVISIONAL. Not the final Top 100.** Live Loyverse and WooCommerce data could not be read from this session (network policy blocks api.loyverse.com and americasstores.com). Everything below is built from (a) the 22 June 2026 Loyverse-based reorder export found in Google Drive, (b) the purchase orders and shipments documented in Box and Gmail, (c) the owner's priority list and the 16 pictures supplied on 7 September. Every stock figure is a projection and must be checked against Loyverse before a purchase is placed.

## 1. Decision inputs confirmed by the owner

| Input | Value |
|---|---|
| Target sailing | MAERSK PITTSBURGH 636E, booking 275717176, ETA Nouakchott 5 Oct 2026 (cargo cut-off reads as 8 Sep on the Box folder; not confirmed) |
| Budget | 3,000 USD (unknown whether it excludes freight/duties or Equal/Splenda) |
| Inventory | Owner states Loyverse is up to date (not verifiable from here) |
| Objective | Shelf completeness for the website, with a named priority list |
| Pictures | 16 images, all to be treated as purchase candidates (red marks carry no meaning) |

## 2. Assumptions used in the model (state them, do not hide them)

| Assumption | Value | Why |
|---|---|---|
| Demand rate | Units sold 22 Mar–22 Jun 2026 ÷ 93 days | Only sales history available |
| Stock today | max(June on-hand, 0) + PO1057–PO1064 (arrived 22 Jun) − rate × 77 days | 77 days have elapsed since the snapshot; receipts from CLEMENTINE MAERSK (3 Aug, PO1065–PO1067) are unknown, so many lines will project to zero even if they were restocked in August |
| Incoming | Dollar Tree PO1068 (4 orders of 1 Jul, before returns) and the Sam's Club in-club purchase of 21 Aug (presumed PO1071), both on MAERSK SELETAR, ETA 21 Sep | Burlington PO1069/1070 and Amazon PO1072/1073 contents are photographs only, not itemised |
| Coverage horizon | 77 days from today (through ~23 Nov): arrival of the sailing after next (~2 Nov at a 2-week cadence) plus 21 days safety | Matches the observed Jun 22 / Jul 20 / Aug 3 / Sep 21 / Oct 5 cadence |
| Exchange rate | 40 MRU per USD | June costs are in MRU |
| New-line envelope | 700 USD of the 3,000 reserved for the priority list and picture items with no sales history | Owner objective is shelf completeness |

## 3. Inventory already on the way (never counted as on-hand)

**MAERSK SELETAR 633E, container MRSU7070270, ETA 21 Sep 2026**

| Lot | PO | Supplier | What is known |
|---|---|---|---|
| 26552 | PO1068 | Dollar Tree order 22790183630 | 7 SKUs, 336 units (see table below) |
| 26586 | PO1068 + PO1069 + PO1070 | Dollar Tree + Burlington | DT orders 22790181395/181928/182277 itemised below; Burlington contents = 43 photos, not itemised |
| 26593 + 26594 | PO1071 | Sam's Club | "88 items + 2 items"; only the 21 Aug in-club receipt is known |
| 26598 | PO1072 + PO1073 | Amazon | 11 items, 34 photos, not itemised |

Dollar Tree PO1068 itemised (before the returns credited on 17, 25 and 26 July of 45, 60, 264 and 195 USD, and one cancellation on 4 July, item unknown):

| DT SKU | Item | Units |
|---|---|---|
| 395517 | Scope mouthwash 250 ml | 48 |
| 334116 | ValuHealth Day/Night Cold & Flu 12 ct | 64 |
| 878616 | Lady Speed Stick Invisible Dry | 60 |
| 293033 | Brush Buddies charcoal toothpaste | 120 |
| 333702 | Luminant 4 toothbrushes | 90 |
| 202981 | Colgate Classic Clean 3 toothbrushes | 72 |
| 333751 | Swan Spring Mint rinse | 120 |
| 937533 | Halls Menthol Cherry 14 ct | 96 |
| 357953 | Power Stick Intensity body spray | 36 |
| 324586 | Colgate charcoal whitening 2.2 oz | 96 |
| 162631 | Travel toothbrush cases 2 ct | 24 |
| 125260 | Coralite pain relief patches | 48 |
| 263907 | Dove beauty cream tins | 72 |
| 405360 | Thera pain relief cream | 80 |
| 333838 | People's Choice Biotin | 36 |
| 331065 | Old Spice Pure Sport 0.8 oz | 48 |
| 334222 | Quality Plus anti-diarrheal | 72 |
| 333832 | People's Choice fish oil | 36 |
| 225544 | Coralite pain relief balm | 72 |
| 333827 | People's Choice B12 | 36 |
| 386911 | People's Choice women's iron | 36 |
| 260709 | Palmer's coconut lip balm | 36 |
| 379620 | XtraCare vapor inhaler | 48 |

Sam's Club 21 Aug in-club receipt (presumed PO1071): Capri Sun 40-pk ×5, Coca-Cola ×5 cases, Pepsi 36-can ×3, Sprite ×2 cases, Poppi ×10, Dr Pepper 35-pk ×1, bath tissue ×1, Takis, Wise variety, Goldfish 36 ct, AriZona ×5 cases, Dole pineapple ×6, Friskies ×1, Skittles fun size ×1.

**MAERSK PITTSBURGH 636E, booking 275717176, ETA 5 Oct 2026 (already loaded or at warehouse):** Equal 1000-ct orders 268–278 (approximately 1,504 boxes) and 19 packs of Member's Mark paper towels. This is wholesale volume, not store demand, and is excluded from the store budget in this model.

## 4. Data-integrity flags found so far

1. 41 of the June top-100 items carried negative stock in Loyverse; sales were recorded against stock never received. The owner reports inventory is now current; this must be confirmed line by line.
2. AriZona Fruit Punch (SKU 10071) and Mucho Mango (10007) show "available" on the website while the June Loyverse data had them at −14 and −9.
3. 33 of the June top-100 had no supplier assigned in Loyverse; 7 had no cost (Advil PM 10440, Hershey's caramel 10396, Friskies Pate 10034, Splenda Stevia 10032, Wildflower honey 10249, Colgate toothbrush 10189, Pepto Bismol 10254). These cannot be budgeted.
4. Website listing "Crest Complete Scope Outlast Ultra Toothpaste 63 oz" is a typo for 6.3 oz.
5. Dollar Tree item codes change between orders (Power Stick 10607 vs 357953; anti-diarrheal 10660 vs 334222; pain cream 10666 vs 405360). Loyverse SKUs should be mapped to a stable internal code.
6. PO contents for Burlington (PO1069/1070), Amazon (PO1072/1073) and Sam's (PO1071) exist only as photos; there is no packing list to receive against in Loyverse.

## 5. Provisional shortlist funded within 3,000 USD (35 lines, 2,300 USD) — verify each on-hand in Loyverse first

Priority: URGENT = projected to be out before 5 Oct. Need = 77-day demand − projected stock − confirmed incoming. Fund = quantity fitted into the budget in four-week slices so that money is spread across lines rather than sunk into one.

| # | Product | SKU | Supplier | Sold 93d | Avg/wk | Proj. stock | Incoming | Need | Fund qty | Unit cost USD | Line USD | Priority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Colgate MaxFresh Mini Breath Strips 206 g | 10043 | Sam's Club | 895 | 67.4 | 0 | 0 | 742 | 270 | 3.40 | 918.00 | URGENT |
| 2 | Colgate Anticavity 226 g | 10005 | Sam's Club | 506 | 38.1 | 0 | 0 | 419 | 153 | 2.25 | 344.25 | URGENT |
| 3 | Sour Patch Kids / Swedish Fish fun size | 10546 | Sam's Club | 393 | 29.6 | 0 | 0 | 326 | 119 | 0.12 | 14.28 | URGENT |
| 4 | Paper towels 150 sheets | 10041 | Sam's Club | 121 | 9.1 | 0 | 0 | 101 | 37 | 1.68 | 62.16 | URGENT |
| 5 | Poland Spring 500 ml | 10245 | Sam's Club | 84 | 6.3 | 0 | 0 | 70 | 26 | 0.23 | 5.98 | URGENT |
| 6 | Secret Invisible Powder Fresh 2.6 oz | 10140 | Sam's Club | 56 | 4.2 | 0 | 0 | 47 | 17 | 3.38 | 57.46 | URGENT |
| 7 | Irish Spring bar 113 g | 10201 | Unassigned | 48 | 3.6 | 0 | 0 | 40 | 15 | 0.70 | 10.50 | URGENT |
| 8 | Colgate Baking Soda & Peroxide 141 g | 240096 | Dollar Tree | 45 | 3.4 | 0 | 0 | 38 | 24 | 1.57 | 37.68 | URGENT |
| 9 | Gillette Cool Wave clear gel | 10022 | Sam's Club | 43 | 3.2 | 0 | 0 | 36 | 13 | 4.25 | 55.25 | URGENT |
| 10 | Snickers 50 g | 10229 | Unassigned | 34 | 2.6 | 0 | 0 | 29 | 11 | 0.50 | 5.50 | URGENT |
| 11 | Degree Shower Clean 74 g | 10169 | Unassigned | 28 | 2.1 | 0 | 0 | 24 | 9 | 3.25 | 29.25 | URGENT |
| 12 | Crest Scope One 4-pack Original Mint | 10347 | Burlington | 27 | 2.0 | 0 | 0 | 23 | 9 | 7.50 | 67.50 | URGENT |
| 13 | Hershey's Special Dark zero sugar minis | 10045 | Unassigned | 27 | 2.0 | 0 | 0 | 23 | 9 | 0.23 | 2.07 | URGENT |
| 14 | Degree Men Advanced Protection | 10212 | Unassigned | 23 | 1.7 | 0 | 0 | 20 | 7 | 3.75 | 26.25 | URGENT |
| 15 | Colgate Total Whitening 6 oz (5-pack, picture 6) | 10336 | Sam's Club | 23 | 1.7 | 0 | 0 | 20 | 7 | 4.00 | 28.00 | URGENT |
| 16 | Friskies Gravy Pleasers 55 oz | 10643 | Unassigned | 22 | 1.7 | 0 | 0 | 19 | 7 | 42.50 | 297.50 | URGENT (review cost) |
| 17 | Assured 5-blade razors 3-pc | 10592 | Unassigned | 21 | 1.6 | 0 | 0 | 18 | 7 | 1.57 | 10.99 | URGENT |
| 18 | Huggies Natural Care wipes | 10382 | Sam's Club | 21 | 1.6 | 0 | 0 | 18 | 7 | 1.93 | 13.51 | URGENT |
| 19 | People's Choice Melatonin | 333831 | Dollar Tree | 21 | 1.6 | 0 | 0 | 18 | 12 | 1.57 | 18.84 | URGENT |
| 20 | Sensodyne Repair & Protect 96 g | 10257 | Sam's Club | 20 | 1.5 | 0 | 0 | 17 | 7 | 5.38 | 37.66 | URGENT |
| 21 | Excedrin Extra Strength 4 ct | 10657 | Unassigned | 19 | 1.4 | 0 | 0 | 16 | 6 | 1.57 | 9.42 | URGENT |
| 22 | People's Choice Vitamin C 30 ct | 333836 | Dollar Tree | 19 | 1.4 | 0 | 0 | 16 | 12 | 1.57 | 18.84 | URGENT |
| 23 | April Bath coconut bath mitts | 334185 | Dollar Tree | 18 | 1.4 | 0 | 0 | 15 | 12 | 1.57 | 18.84 | URGENT |
| 24 | Gurunanda dual floss picks 60 ct | 353377 | Dollar Tree | 18 | 1.4 | 0 | 0 | 15 | 12 | 1.57 | 18.84 | URGENT |
| 25 | Oral-B Cavity Defense 4-pack charcoal | 10598 | Burlington | 17 | 1.3 | 0 | 0 | 15 | 6 | 5.00 | 30.00 | URGENT |
| 26 | Disposable food gloves 500 ct | 10349 | Sam's Club | 16 | 1.2 | 0 | 0 | 14 | 5 | 3.75 | 18.75 | URGENT |
| 27 | Equal Original 100 packets (retail) | 10011 | Unassigned | 16 | 1.2 | 0 | 0 | 14 | 5 | 1.50 | 7.50 | URGENT |
| 28 | AriZona Fruit Punch 591 ml (picture 8) | 10071 | Unassigned | 15 | 1.1 | 0 | 0* | 13 | 5 | 0.72 | 3.60 | URGENT |
| 29 | Crest Scope One 4-pack Clear Mint | 10597 | Burlington | 15 | 1.1 | 0 | 0 | 13 | 5 | 7.50 | 37.50 | URGENT |
| 30 | April Bath puff wooden handle | 317200 | Dollar Tree | 15 | 1.1 | 0 | 0 | 13 | 12 | 1.57 | 18.84 | URGENT |
| 31 | Crest Pro-Health Advanced toothpaste | 10380 | Sam's Club | 14 | 1.1 | 0 | 0 | 12 | 5 | 4.00 | 20.00 | URGENT |
| 32 | Crest Pro-Health Advantage mouthwash | 10152 | Unassigned | 14 | 1.1 | 0 | 0 | 12 | 5 | 4.55 | 22.75 | URGENT |
| 33 | Dove Men antiperspirant | 10006 | Sam's Club | 14 | 1.1 | 0 | 0 | 12 | 5 | 5.78 | 28.90 | URGENT |
| 34 | Sumthin' Sweet apple fruit slice pops | 10060 | AAA Wholesale | 11 | 0.8 | 0 | 0 | 10 | 4 | 0.17 | 0.68 | URGENT |
| 35 | AriZona Watermelon 591 ml | 10243 | Sam's Club | 9 | 0.7 | 0 | 0* | 8 | 3 | 0.90 | 2.70 | URGENT |

\* 5 cases of AriZona were bought at Sam's Club on 21 Aug (flavour unknown); if they are Fruit Punch / Watermelon / Mucho Mango, lines 28, 35 and the Mucho Mango line below are already covered.

Funded totals by supplier: Sam's Club 14 lines, 674 units, 1,606.90 USD; Unassigned 11 lines, 86 units, 425.33 USD; Burlington 3 lines, 20 units, 135.00 USD; Dollar Tree 6 lines, 84 units, 131.88 USD; AAA Wholesale 1 line, 4 units, 0.68 USD. Total 2,299.79 USD. Remaining envelope for new lines: 700 USD.

## 6. Lines that show a need but are not funded (ranks 36–72) — buy only if the shortlist above is verified as not needed

Advil PM (10440, no cost), Hershey's zero-sugar caramel (10396, no cost), Friskies Pate (10034, no cost), SMYL charcoal flosser (425723), People's Choice Vitamin E (333837), Colgate Super Flexi charcoal toothbrush (10232), Quaker Oats 4.52 kg (10046, 12.47 USD each), Splenda Stevia (10032, no cost), Swan Multi-Action mouthwash (10435), People's Choice Calcium (10659), People's Choice Magnesium (397290), Febreze Gain heavy duty (10580, 12.50 USD), Dove Pink bar (10168), Dr Foster collagen (10417, 30.75 USD), Wildflower honey (10249, no cost), AXE Phoenix body wash (10000), Olay Ultra Moisture (10141), MeiJei hand cream (10290), AriZona Mucho Mango (10007, picture 9), AAA batteries (10662), Purified water (10246), Grin Kiddo flossers (366190), Hydro-beauty wipes hydrating (10261) and anti-aging (10635), Colgate toothbrush (10189, no cost, picture 15 candidate), Halls (10196), Olay Peach body wash (10018), Power Stick Cool Blast (357951), Spa Luxury heat defense (391473), Swan Ice Mint (333752), Arm & Hammer towelettes (367736), Crest Pro-Health One 3-pack (10715), ValuHealth allergy (334107), Degree Cool Rush (10158, picture 16), Amoray Epsom salt (10209), Pepto Bismol (10254, no cost), Wise chips (10685).

## 7. Lines already covered by SELETAR or by projected stock — do not reorder now

Brush Buddies toothpaste (120 incoming), ValuHealth cold & flu (64), Luminant toothbrushes (90), Lady Speed Stick (60), Colgate Classic Clean toothbrushes (72), Swan Spring Mint (120), Halls cherry (96), Power Stick Intensity (36 + 10 on hand), Colgate charcoal 2.2 oz (96), travel cases (24), Coralite patches (48), Coralite balm (72), Dove beauty cream (72), Thera pain cream (80), Biotin (36), fish oil (36), B12 (36), iron (36), Palmer's lip balm (36), vapor inhaler (48), Old Spice Pure Sport (48), anti-diarrheal (72), Kool-Aid Jammers (~116 projected), Colgate 2-in-1 (~29), Dove White bar (~18), bath towels 10029 (~23, picture 14), bath sponges 207665 (~8, picture 7), Wizard Aero (~8).

## 8. Products from the pictures

| Pic | Product | Loyverse match | Projected stock | Incoming | 60-day sales | Recommendation | In shortlist? |
|---|---|---|---|---|---|---|---|
| 1 | Crest 3D White 3.3 oz | none found | n/a | none | no history | New line, starter 12 (new-line envelope) | Yes, envelope |
| 2 | Crest Plus Scope + Whitening | none found | n/a | none | no history | New line, starter 12 | Yes, envelope |
| 3 | Colgate Optic White Stain Fighter 4.8 oz | none found | n/a | none | no history | New line, starter 12 | Yes, envelope |
| 4 | Member's Mark Omega-3 900 mg + D3 200 ct (MRU 900) | none in June top 100 | unknown | none | unknown | Starter 6 at Sam's Club | Yes, envelope |
| 5 | Colgate Sparkling White Baking Soda 8 oz | none (240096 is the 5 oz variant, 45 sold/93 d) | n/a | none | proxy demand strong | Starter 12; consider instead of 240096 if cheaper per gram | Yes, envelope |
| 6 | Colgate Total Whitening 5-pack 6 oz | SKU 10336 | 0 | 0 | 23/93 d | Fund 7 units (line 15) | Yes |
| 7 | April Bath natural sponges (MRU 100) | 207665 | ~8 | 0 | 9/93 d | Covered until ~Nov; not now | No, sufficiently stocked |
| 8 | AriZona Fruit Punch (MRU 50) | 10071 | 0 | 5 Sam's cases, flavour unknown | 15/93 d | Fund 5 (line 28) unless the Sam's cases are this flavour | Yes |
| 9 | AriZona Mucho Mango (MRU 50) | 10007 | 0 | as above | 8/93 d | Need 7, unfunded rank 54 | No, budget |
| 10 | Coca-Cola 355 ml (MRU 40) | not in June top 100 | unknown | 5 cases on SELETAR | unknown | Do not reorder until SELETAR lands | No, incoming |
| 11 | Brush Buddies floss picks 80 ct (MRU 100) | none (293033 is the toothpaste) | unknown | none | unknown | Starter 12 if Dollar Tree carries it | Envelope, low |
| 12 | Bebe 2-pc tongue scrapers (MRU 300) | none | unknown | none | unknown | Starter 6 | Envelope, low |
| 13 | Crest Complete Scope Outlast Ultra 6.3 oz (MRU 150) | 100 units received June (PO1057), not in June top 100 | unknown | none | unknown | Check Loyverse; likely still stocked | No, insufficient information |
| 14 | Member's Mark bath towels 8-pk (MRU 200) | 10029 | ~23 | 0 | 24/93 d | Covered; not now | No, sufficiently stocked |
| 15 | Colgate Zig Zag toothbrush (MRU 100) | possibly 10189 (no cost) | ~0 | 0 | 8/93 d | Need 7, no cost in catalog | No, cost unavailable |
| 16 | Degree Men Cool Rush 2.7 oz (MRU 200) | 10158 | ~7 | 0 | 10/93 d | Need 2; MEDIUM | No, low need |

## 9. Owner priority list — treatment

Existing SKUs: Quaker oats (10046, need 10, unfunded at 12.47 USD each: 125 USD, recommend 4 units from the envelope), Secret deodorant (10140, funded 17), Crest Pro-Health Advanced (10380, funded 5), Crest Scope toothpaste (picture 2, new), Excedrin (10657, funded 6), Colgate Total (10336, funded 7).

Not in the June catalog and therefore new lines with starter quantities from the 700 USD envelope, cost to be confirmed at the shelf: Head & Shoulders 2-in-1, Crest 3D White, magnesium glycinate, Tums, creatine, One A Day Women, medium toothbrush, Tresemmé, zinc, Dove shampoo, whey protein, vitamin D, Cheez-It / Goldfish (Goldfish 36 ct is on SELETAR), Trident, toilet odor eliminator, Vaseline 250 ml, perfume, Dymatize Super Mass Gainer. Eighteen lines at roughly 6 units each is about 110 units; at typical club prices the envelope will not cover whey protein, creatine and mass gainer at 6 each. Recommendation: 2 units each of the three sports-nutrition items, 6 of everything else, and record the actual cost in Loyverse at receipt.

## 10. Products to review before buying again (June data)

| Product | Reason |
|---|---|
| Friskies Gravy Pleasers 55 oz (10643) | 42.50 USD unit cost; 22 sold in 93 days; 297 USD of the shortlist. Confirm retail price and margin before funding |
| Dr Foster collagen (10417) | 30.75 USD cost, 9 sold |
| Wizard Aero odor eliminator (396309) | 18.75 USD cost, 8 sold, 12 on order in June |
| Febreze Gain heavy duty (10580) | 12.50 USD cost, 10 sold |
| Kool-Aid Jammers (10431) | ~116 units projected, healthy, no order |
| Commercial bath towels (10029) | ~23 projected, 1.8/week, no order |
| Equal 1000-ct wholesale | Keep out of the store budget and out of store velocity |

## 11. What is required to turn this into the final report

1. Network access to api.loyverse.com and americasstores.com for this session, or Loyverse exports (Items, Sales by item 9 Jul–7 Sep, Inventory) and a WooCommerce product export in Google Drive.
2. Packing lists for PO1069–PO1073 (or a quick Loyverse purchase order per PO) so incoming can be netted SKU by SKU.
3. Confirmation of the PITTSBURGH cut-off date and whether the 3,000 USD excludes freight.
4. Costs for the seven no-cost SKUs and supplier assignment for the 33 "Unassigned" lines.
