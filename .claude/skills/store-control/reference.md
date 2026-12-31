# store-control reference

Everything the `/store-control` skill relies on. Paths are relative to the repository root.

## Commands

| Command | What it does | Network |
|---|---|---|
| `storectl.py status [--brief]` | runs, data age, report status, token presence, PDFs, git | none |
| `storectl.py init --date D [--kind full\|web] [--force] [--reset-inputs]` | creates `runs/D/`; carries standing rules forward; `--force` rewrites the config but keeps owner answers | none |
| `storectl.py validate --date D [--json]` | missing or stale owner inputs as questions; exit 5 if any | none |
| `storectl.py fetch --date D [--source all\|woocommerce\|loyverse] [--auth auto\|env\|proxy]` | read-only pull into `data/woocommerce/D/` and `data/loyverse/D/`, each with `manifest.json` | GET only |
| `storectl.py run --date D [--only build,forecast,expiry,delta,facts,report,pdfs] [--out DIR] [--set key=value]` | the model and every output | none |
| `storectl.py verify --date 2026-09-07` | rebuilds the frozen 7 September run in a temp folder and compares (bytes; PDFs by text) | none |
| `storectl.py check-secrets [paths]` | refuses token-like values in the staged diff (default) or in paths | none |

`--set` overrides one value for one invocation, e.g. `--set inputs.budget_usd.value=5000` or `--set model.cover_rule=legacy_combined`.
Tests: `python3 -m unittest discover -s data/americas-stores/tests`.

## Files a run produces

For run date `D`, stage exactly these (and nothing from another date):

- `data/woocommerce/D/` and `data/loyverse/D/` (raw pulls and manifests; never headers or tokens)
- `data/americas-stores/runs/D/` (config, owner inputs, master, forecast, envelope, summary, facts, delta, `narrative/`, incoming CSVs)
- `docs/americas-stores/purchasing-report-D.md`, `expiry-check-D.md`, `refresh-D.md`
- `docs/americas-stores/orders/D/purchase-list-<supplier>.pdf`

## Recording owner answers

Edit `data/americas-stores/runs/D/owner-inputs.json` (UTF-8, keep the JSON valid). Set `confirmed_on` to today's date
(YYYY-MM-DD) on every answer, including an accepted default (add `"note": "owner accepted the default"`).

| Question key | Write |
|---|---|
| `this_purchase` | `{"vessel": "MAERSK X 123E", "eta": "2027-02-01", "confirmed_on": "..."}` (ETA in Nouakchott) |
| `next_purchase` | `{"eta": "2027-03-01", "basis": "four-week cadence", "confirmed_on": "..."}` |
| `budget_usd` | `{"value": 4000, "confirmed_on": "...", "note": "goods only"}` |
| `safety_days` | `{"value": 21, "confirmed_on": "..."}` (days; three weeks is 21) |
| `incoming` | a list of lots, then `"incoming_confirmed_on": "..."` (an empty list plus the date means "nothing in transit") |
| `priority_list` | `{"confirmed_on": "...", "items": [...]}` (an empty list plus the date means "no priority list") |
| `previous_purchase` | `{"run": "<earlier run>", "received": true}` or `false`, with a `note` |
| `cost_override:<sku>` | change or delete that entry under `cost_override` |

An **incoming lot** is one entry per container or order, with its packing list in a pipe-delimited file next to the
inputs, `data/americas-stores/runs/D/incoming-<lot>.csv`, columns `sku|item|units|source` (Loyverse SKU, name, units,
where the line came from). Lines without a Loyverse SKU use a placeholder key and an `aliases` entry, or go under
`unmatched` with the SKUs to hold:

```json
{"lot": "MAERSK X 123E", "eta": "2027-01-20", "file": "data/americas-stores/runs/D/incoming-maersk-x.csv",
 "aliases": {"SAMS-COKE": "10240"}, "unit_overrides": {},
 "unmatched": [{"key": "SAMS-AZ", "hold_skus": ["10071", "10007"], "note": "{units} AriZona bottles, flavour unknown"}]}
```

A **priority item** (funded before replenishment): `{"label": "Crest 3D White", "sku": "10044", "qty": 12, "usd_each": null,
"cost_source": "Loyverse cost", "note": "..."}`. `sku: null` is a new line (create the SKU before receipt); a
`usd_each` with `"cost_source": "estimate: <where>"` replaces a missing Loyverse cost and must be checked at the shelf.

**Screenshots** go in `screenshot_sets`: `{"id": "C", "received": "...", "note": "...", "items": [...], "extra": [...]}`.
For every product visible in a screenshot add an item `{"num", "label", "sku", "match", "rec"}`. Match by SKU or
barcode first, then by brand, name and size against `master.csv`; never guess. When no match is sure, use
`"sku": null` and `"match": "SCREENSHOT PRODUCT — MATCH NOT CONFIRMED (...)"`. Put the quantities to buy for lines that
the replenishment model would not fund in `extra` (same shape as a priority item, without `label`). Say why a screenshot
product is not bought (stock already covers it, lot in transit, landed margin below zero, no cost, not a store product).
Red marks on screenshots carry no meaning.

Standing rules carried forward by `init` (change only when the owner says so): `exclude`, `wholesale`,
`cost_override` (applies only while Loyverse still shows `when_loyverse_cost`), `flagship` (applies only while the
price is below `while_price_below`), `expiry_overrides` (keyed on SKU and tag; lapse when the tag changes),
`pack_sizes`, `rename`, `supplier_notes`, `funding`, `landed_factor`, `fx_mru_per_usd`.

## Narrative slots

Six Markdown files in `data/americas-stores/runs/D/narrative/`, in English, formal, paragraphs or short numbered
lists, no headings (the report adds them). Quote figures only from `facts.json` or the report's computed tables, in the
same rounding; write dates in full ("19 October 2026"). The lint flags any other 3+ digit figure, any slot copied
unchanged from the previous run, and dates older than the previous run.

| Slot | Section | Write |
|---|---|---|
| `decision_summary.md` | 1 | the five decisions that matter most for this purchase, each one sentence of fact and one of action |
| `integrity_notes.md` | 3 | which integrity counts change this purchase, and which to fix first in Loyverse |
| `review_before_reorder.md` | 16 | lines to reprice, correct or stop, with the landed margin and the price that fixes it |
| `category_strategy.md` | 17 | categories to expand, keep, reduce or restructure, from sections 7 and 8; not by SKU count |
| `website.md` | 18 | concrete changes to americasstores.com: availability, prices, names, listings without stock, best sellers to feature |
| `checklist.md` | 19 | owner actions before and after the purchase, in order (the report already lists the computed items) |

## Model rules

- Sales window: the run date and the 60 days before it (61 days). Demand = units ÷ 61; a line at zero stock is measured
  over the days it was on the shelf (at least 7), capped at 1.5× the window rate; a line that sold out before the
  window uses its earlier selling days (at least 30).
- Horizons: this purchase lands at `this_purchase.eta`; the next at `next_purchase.eta`; cover runs to the next arrival
  plus `safety_days`.
- Urgency (`gap_aware`): URGENT if the shelf is empty at any point before this purchase lands; HIGH before the next;
  MEDIUM if there is still a need before cover ends; OK otherwise. Each incoming lot counts from its ETA, so a line can
  be URGENT with a **shelf gap** although stock is on the water. `days_cover` still means on hand plus incoming;
  `days_cover_on_hand` is on hand only.
- Need = demand to the end of cover − on hand − incoming. Funding: priority list and screenshots first, then the
  flagship line, then 28-day slices in priority order (14 days, once, for landed margins under 15 percent; Dollar Tree
  in cases of 12); lines whose landed cost exceeds the price, lines with no cost, held lines and slow lines (fewer than
  six units per horizon, outside the Top 100) are not funded.
- Wholesale lines (Equal and Splenda bulk, water, paper towels) are outside the store budget; the generic "Article"
  register line is excluded.

## Report status

The report says **FINAL** only when Loyverse was pulled on the run date, no owner question is open and all six
narrative slots exist. Otherwise **PROVISIONAL**, with the reasons on its second line. Never describe a PROVISIONAL
report as final.

## Delta

`refresh-D.md` compares with the latest earlier run for the website, and with the latest earlier full run for Loyverse:
listings added or removed, stock flips, prices, listings without stock; catalogue, stock, price, cost, supplier and
expiry-tag changes; the same SKU under a new name (possible SKU reuse); sales since the previous run; whether the
previous purchase arrived (funded lines whose stock rose); and how many URGENT and OK calls came true.

## Frozen runs

- `2026-09-07`: the 7 September purchase (PITTSBURGH sailing, 4,000 USD). Its inputs and outputs stay at their old
  paths; `verify` proves they regenerate. Its report generator is `legacy/make_report_2026_09_07.py`.
- `2026-09-16`: website-only snapshot; `website-delta-2026-09-16.md` was written by hand from it.
- `model.py`, `model2.py`, `june_top100.csv`, `model_out2.json`: the June provisional model, kept for the record.

## Standing owner decisions

| Date | Decision |
|---|---|
| 7 Sep 2026 | Expiry tags must be read in every session. The tags on Colgate MaxFresh 10043 (2026/08) and Colgate Anticavity 10005 (2026/06) are not real. |
| 7 Sep 2026 | The budget is goods only; freight and duty are 10 percent of goods value. |
| 7 Sep 2026 | Red marks on screenshots carry no meaning; every screenshot product is considered. |
| 7 Sep 2026 | The owner's priority list is funded before replenishment. |
| Standing | Loyverse and WooCommerce are read-only; the token is never written or pasted in chat. |
