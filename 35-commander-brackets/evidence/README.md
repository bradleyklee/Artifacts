# Commander checker collection — four-deck regression (v4)
2026-12-31. Primary deliverable: **regression/report/ratings.csv**; also see REPORT.md, power_scores.csv, status_matrix.csv, regression/observations.csv, components.csv and repeat_tests.csv.

## Result

Four frozen public Moxfield lists, each 100 cards including explicitly specified commander. 62 distinct attempted tool–deck pairs: 46 usable ratings, 8 partial, 4 no result, 3 wrong commander, 1 blocked. Thirteen tools yielded at least one usable rating; ten completed all four. A prior 33-attempt audit is retained separately. The new live tests were performed through actual online browser forms using the normalized frozen data, with exact field-content verification before submission; result identity/count was checked where available. One BrackCheck deck (Golden Spiral) stalled twice; Playgroup and Iluro gave partial service results, excluded from usable ratings. Three RateMyDecks results previously inferred the wrong commander. Prior results, not fresh attempts, are used for ScryCheck, CommanderSalt, ArcMind, EDHcheck and RateMyDecks.

Repeatability: four EDH Power Level exact scores matched the prior observations after the explicit 100-line encoded URL route. Arcum yielded the same prior bracket/band on five additional working tools and the same partial band on Playgroup. These checks do not prove every site's numerical outputs remain stable across future rule/model updates. They also do not test whether a score is predictive of outcomes.

The local Python/Playwright runner is a **portable adapter implementation**, updated using the observed form controls and exact EDH Power Level encoding; the live browser tests used a separate browser environment, not the Python runner. We did not end-to-end execute the Python runner against all remote services here. Nine offline regression tests pass, including stale-hash, wrong-commander and count gates. No actual multiplayer outcome records are in this package.

## Reproduce the archived table (offline)
```sh
python -m unittest -v
python collection.py prepare --manifest baseline/decks.csv --out prepared_baseline
python report.py matrix --prepared prepared_baseline --observations regression/observations.csv --out reproduced-2026-12-31
```
Output is a rating matrix, a status matrix, native power scores and Markdown report. For precise metric units and limitations use the long-form observations and components tables. Never average native scores or turn band endpoints into a single number without an explicit modeling choice.

## Re-run on revised decks and two new decks

1. Export each public Moxfield list as text (include the commander). Create a fresh manifest like baseline/decks.csv with the updated date, explicit commander, deck URL and local list filename. Optional id column stabilizes identity across deck renamings. For partners, delimiter is space-pipe-space; commander count and exact appearance verified. Hyperdrive can be omitted from the active manifest; its historical data stays intact. Export acquisition is manual (no undocumented Moxfield API or private-account access).
2. Normalize and freeze the new input. Printing metadata, foil tags, Moxfield tags and excluded sections are stripped; malformed or non-100-card input rejected. Every canonical list and payload has a SHA-256. The URL-encoded EDH Power Level route now expands quantities to 100 explicit card rows, including repeated basics.
```sh
python collection.py prepare --manifest new/decks.csv --out prepared-new
```
3. Install the optional browser dependency on your own machine, and submit public lists only:
```sh
python -m pip install playwright
python -m playwright install chromium
python collection.py run --prepared prepared-new --out new-capture \
  --tools edhpower podbalance powermeter brackcheck mtginsider goodbuddies scrollvault edhoptimizer \
  --submit --wait-seconds 45
```
The registry contains 24 entries (22 candidate ranking tools and two supporting/host entries). Sixteen adapters are configured (the remaining eight require operator interaction). Select tools in small batches. The browser runner remains a work in progress: it captures visible text, URL, raw hash, payload hash, source deck hash and expected commanders. Tool selectors, dynamic results, session/state and rules may change. It intentionally does not silently trust inferred commanders, form/pending pages, or parse result ratings from arbitrary site text. For special fields that are tab/popup dependent, use manual review or adjust the adapter after observing actual controls. No CAPTCHA bypass or account/credit purchase. For CommanderSalt and other mutable URL-only inputs, opt in separately with --allow-live-url, and verify returned deck matches frozen list. --manual displays a browser for manual registry routes; only use public authorized decks.
4. Generate a review template from the captured receipts. Review the visible result (not the original form), manually fill observed_commander, card_count if shown, bracket_min/max, optional floor, strength_bracket and native score, and set status=valid only after verification; mark partial or wrong_commander as appropriate. One approved observation per tool/deck/revision; repeats belong in a separate log.
```sh
python report.py review --prepared prepared-new --results new-capture --out new-review.csv
# Review and fill actual result fields in new-review.csv.
python report.py matrix --prepared prepared-new --observations new-review.csv --out new-report
```
Matrix generation rejects stale hashes, duplicates, wrong result commanders, non-100 result counts (if reported), invalid bracket ranges, unknown tool and deck IDs. New directories avoid silently overwriting historical runs.

## Reference library and proposal
See NEXT.md for the international curated-sample and local active-meta design sketch. The ScrollVault reference JSON is documented in PRIOR_README.md. Use collection.py import-reference for the published reference file, calibrate.py only on explicitly approved monotone continuous metrics. Do not infer the Gaussian distribution from the four personal decks, or re-rank each local store to force a histogram; the international scale must be stable for comparisons.

## Files
- regression/report/ratings.csv: primary ratings matrix; status_matrix.csv includes partial, blocked and no-result cases. power_scores.csv stores native scores with units.
- regression/observations.csv: 62 unique attempts, provenance, exact deck hashes, separate rule floor and strength bracket where reported.
- regression/repeat_tests.csv: 9 successful repeat comparisons, 2 repeated partial checks, 1 retry without a result.
- regression/components.csv: selected scalar components; observed values only, no invented missing values.
- regression/build_baseline.py, components.py: deterministic construction of this transcribed regression evidence. No network.
- prepared_baseline/: the four frozen normalized inputs and all per-tool payloads.
- baseline/: read-only original archived lists and prior observations.
- registry.csv, collection.py, report.py, calibrate.py: reusable pipeline.
- NEXT.md, PRIOR_README.md: next-stage proposal and previous milestone documentation.
