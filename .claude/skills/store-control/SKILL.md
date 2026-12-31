---
name: store-control
description: America's Stores control panel (Nouakchott store). Refreshes Loyverse (read-only) and americasstores.com data, re-runs the purchasing model, the expiry check, the purchasing report and the per-supplier purchase-list PDFs, and summarises what changed since the last run in a reply short enough for a phone. Also explains Remote Control setup, so the freight folder on the owner's computer can be driven from the Claude app.
when_to_use: The owner asks to refresh or update the store data, rebuild the purchase list or the supplier PDFs, see what changed in stock, sales, expiry tags or the website, check the store status, re-run with a new budget, vessel date or priority list, or set up remote or phone access ("remote control", "from my phone"). Also in French, Spanish and Arabic, e.g. "actualiser le magasin", "actualizar la tienda", "تحديث المتجر", "حالة المتجر".
argument-hint: "[refresh|status|rebuild|setup] [--date YYYY-MM-DD]"
allowed-tools: Bash(python3 data/americas-stores/storectl.py *) Bash(python data/americas-stores/storectl.py *) Bash(py -3 data/americas-stores/storectl.py *) Bash(git status *) Bash(git diff *) Bash(git log *) Read Grep Glob
---

# /store-control

One command for the America's Stores purchasing cycle: pull the data, rebuild the model, write the report and the
supplier lists, and tell the owner what changed. Everything runs through one script, `data/americas-stores/storectl.py`
(standard-library Python 3.9+, plus `reportlab` for the PDFs). Details of every file and rule: [reference.md](reference.md).

## 1. Read the arguments

Arguments: `$ARGUMENTS`

Take the first word as the mode, in any of the owner's languages:

| Mode | Words |
|---|---|
| `refresh` (default when empty) | refresh, update, run, actualiser, mettre à jour, actualizar, تحديث, حدّث |
| `status` | status, état, estado, الحالة, حالة |
| `rebuild` | rebuild, recalculate, recalculer, recalcular, إعادة الحساب |
| `setup` | setup, remote, remote-control, rc, phone, téléphone, teléfono, الهاتف, التحكم عن بعد |

`--date YYYY-MM-DD` sets the run date; default is today in UTC (Nouakchott is on UTC). Any other text: run `status`
first, then do what the text asks with the commands below.

## 2. Find Python, then check status (always first)

Run `python3 data/americas-stores/storectl.py status`. If `python3` is not found, use `python` instead, and on Windows
`py -3`; use the same interpreter for every command below (they are written with `python3`). If none exists, tell the
owner Python 3 is needed and point to [remote-control-setup.md](remote-control-setup.md) section C or D. `status`
never needs the network and never fails; read it before doing anything else.

## 3. Rules that always apply

- **Read-only.** Never change Loyverse or WooCommerce. `storectl` only sends GET requests; do not call those APIs any other way.
- **The Loyverse token is never written, printed, committed or asked for in chat.** On the owner's computer it lives in
  the `LOYVERSE_TOKEN` environment variable; in a cloud session it is a saved credential that the network proxy adds.
  If the owner pastes a token in chat, do not repeat it; tell them to revoke it in Loyverse and save a new one the safe way.
- **Expiry tags are read on every run** (owner, 7 September 2026). Loyverse categories hold expiry months. Report the
  expiry list every time; flag funded lines whose stock carries a due tag.
- **Stock in transit is never stock on hand.** It counts only from its ETA (cover rule `gap_aware`).
- **The owner's priority list and screenshot products are funded before replenishment.** Red marks on the owner's
  screenshots carry no meaning (owner, 7 September 2026).
- **The budget is goods only**; freight and duty, 10 percent of goods value, are paid separately. All margins are landed margins.
- **Interview before the final list.** Missing or stale owner inputs become questions; never invent answers.
- **Never invent figures.** Every number in a reply or in the narrative comes from `facts.json` or the computed tables.
- **Language.** Reply in the owner's language (Arabic means Modern Standard Arabic), formal tone. Reports, narrative and
  PDFs stay in English.

## 4. Mode `setup`

Follow [remote-control-setup.md](remote-control-setup.md). In a cloud session, say in one line that Remote Control
starts on the owner's own computer, not here, then follow its section A.

## 5. Mode `refresh` (default)

Let `D` be the run date.

1. **Start the run.** `python3 data/americas-stores/storectl.py init --date D` (safe to repeat; it never discards owner answers).
2. **Interview.** `python3 data/americas-stores/storectl.py validate --date D --json`. Exit 5 means questions are open.
   Ask them with AskUserQuestion, at most four per call, each with the stored default as the first option and
   "I don't know: use the default" as another. Record every answer in `data/americas-stores/runs/D/owner-inputs.json`
   exactly as [reference.md](reference.md) "Recording owner answers" describes, setting `confirmed_on` to today.
   Re-run `validate` until it exits 0. If nobody can answer (an unattended run), go on with the defaults: the report
   then stays PROVISIONAL and lists the open questions.
3. **Pull the data.** `python3 data/americas-stores/storectl.py fetch --date D`. WooCommerce is pulled first and needs no token.
   - Exit 2 or 3 (no token, or token refused). In a cloud session: if the `request_credential` tool exists, call it
     for host `api.loyverse.com` (bearer, "Loyverse read-only token"), then repeat the fetch once. On the owner's computer:
     point to [remote-control-setup.md](remote-control-setup.md) "Loyverse token". If it still fails, switch to a
     website-only run: `init --date D --kind web --force`, then `run --date D`, and say that stock, sales and the
     purchase list were not recalculated.
   - Exit 4 (network or proxy blocked): say which host was blocked and stop the fetch; do not work around it.
4. **Build everything.** `python3 data/americas-stores/storectl.py run --date D`. Exit 5: inputs still missing, go back to step 2.
   Exit 6: `reportlab` is missing; run `python3 -m pip install --user reportlab`, then `run --date D --only pdfs`.
5. **Write the narrative.** Read `data/americas-stores/runs/D/facts.json`, `docs/americas-stores/refresh-D.md` and
   `docs/americas-stores/expiry-check-D.md` (never `forecast.json`; it is over 1 MB). Write the six slots in
   `data/americas-stores/runs/D/narrative/` as [reference.md](reference.md) "Narrative slots" describes.
6. **Re-render and lint.** `python3 data/americas-stores/storectl.py run --date D --only report,pdfs`. Fix every `lint:`
   line in the narrative and re-render until none is left, or explain any that stay.
7. **Secret check.** Stage only this run's files (list in [reference.md](reference.md) "Files a run produces"), then
   `python3 data/americas-stores/storectl.py check-secrets`. It must report nothing token-like; if it does, unstage and stop.
8. **Reply** (section 9) and attach the report and the PDFs with a file-sending tool if one exists; otherwise give their paths.
9. **Ask before committing.** One AskUserQuestion: commit and push this run? In a cloud session say that the container
   is temporary, so an unpushed run is lost. Commit on the current branch with a message that names the run date.

## 6. Mode `rebuild`

For changed owner inputs (budget, vessel date, safety stock, priority list, screenshots) on the same data: steps 2, 4,
5, 6, 7, 8, 9 of section 5, without fetching. If `D` has no fetched data yet, say so and offer `refresh`.

## 7. Mode `status`

Run `status` and answer in at most eight lines: age of the last full run and its report status, data freshness, open
owner questions, token presence (never the value), PDFs, uncommitted files. No network, no changes.

## 8. Exit codes

| Code | Meaning | Do |
|---|---|---|
| 0 | done | continue |
| 1 | error | read the message; fix the cause; never retry blindly |
| 2 | no Loyverse token | section 5 step 3 |
| 3 | token refused (401/403) | the token is wrong or revoked; ask for a new one the safe way |
| 4 | network or proxy blocked | name the host; stop the fetch |
| 5 | owner inputs incomplete | interview (section 5 step 2) |
| 6 | reportlab missing | install it; re-run the PDFs |

## 9. The reply (twelve lines at most, owner's language)

1. Report status, FINAL or PROVISIONAL, and the reason in a few words.
2. Sales since the previous run: receipts, units, MRU.
3. Website: products in stock against listed, and the change since the previous run.
4. Whether the previous purchase arrived: funded lines whose stock rose.
5. Top 100: out of stock today, and empty before this purchase lands.
6. Expiry: lines tagged at or before this month, and funded lines with a due tag.
7. Proposed spend by supplier, and the total against the budget.
8. Open questions, if any, as one line.

Then the paths of the report, the expiry list, the refresh note and the PDF folder. No tables in the reply.

## 10. Never

- Never edit the frozen runs `2026-09-07` and `2026-09-16`, or the files they produced; `storectl` refuses unless `--force`, and `--force` is not for them.
- Never commit a token, a `.env` file or raw data from another date.
- Never count in-transit stock as on hand, and never drop the expiry check.
- Never present a PROVISIONAL report as final.
