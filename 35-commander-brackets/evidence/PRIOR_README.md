# Commander checker collection v3
31 December 2026 • reusable research pilot — not a simulator

## Scope and results

The baseline is the four public Moxfield exports from the previous audit, copied unchanged.
We expanded web discovery using search queries for Commander bracket checker/calculator,
EDH power-level analyzer, rank algorithm, automated calculator/API, and combo detection.
Registry: 24 distinct entries, including 22 candidate rank tools, a combo-only tool and
Moxfield itself. This is a broad discovery pass, not proof that every tool on the web was found.
Several are products rather than published algorithms. The registry separates confirmed,
partial, inaccessible and untested sources. The web search was through the available search
service, not a claim to reproduce Google's exact search ranking.

- Six checkers previously attempted on all four decks: 24 attempts, 19 usable results.
- Nine additional checker attempts on Universal Computer: six usable bracket estimates,
  one partial result, one no-result, one security verification block.
- Total 33 attempts, 25 usable results. No new results are invented for the other three decks.
- Universal Computer: 12 usable estimates. Five exactly B3, four exactly B2, one exactly
  B4, one B1–2 band, one B2–3 borderline (leans B2).
- B2 can coexist with a T5–6 estimated win window (BrackCheck), and B3 with a maximal
  win-speed rating (Commander Power Meter). This may reflect different definitions
  rather than a coding defect. It is exactly why the estimates must be decomposed.
- No actual match win/loss data is included in this pilot.
- Data transcribed from browser-visible results; original six audit rows copied verbatim.
  The new Python browser runner has **not** been live-tested end-to-end on all tools:
  this environment's browser access is separate from the local script execution.
  Selector failures, changing forms, rate limits, login walls, etc. remain possible.
  Most tools do not expose public documented programmatic submission APIs.

## Reproduce

Requires Python 3.10+; no third-party dependencies for normalization / preparation / tests.
Run from this directory:

```sh
python -m unittest -v
python collection.py prepare --manifest baseline/decks.csv --out prepared-2026-12-31-r2
```

Each deck directory stores its original export, normalized commanders/mainboard with
SHA-256, and 24 tool-specific input payloads. Prepared baseline is included. For every
new pull use a NEW output directory; no silent overwrite. Input order is normalized
deterministically (mainboard alphabetical); the commander(s) always precede it.
Exact payload hashes are retained. Some checkers may mistakenly infer a commander,
so human output approval is mandatory before using the data.

### Update decks from Moxfield

1. Open the public URL listed in baseline/decks.csv. Export/copy the full text list
   (prefer commander plus main deck, not Arena-only export; Moxfield tags/set IDs/foils OK).
2. Create a new decks.csv manifest and fresh decklists/ directory. Keep deck IDs stable
   across snapshots via the optional id column. The commander column must contain the
   exact full name (multiple commanders separated by space-pipe-space). Copy and verify
   the current revision/date as recorded separately. No guess of first legendary card.
3. Run prepare on that manifest. An export lacking the commander or with a count other
   than 100 is rejected; sideboards, companions, considering and tokens are excluded.
   The canonical snapshot is the card names and quantities, not printing metadata.
4. Compare deck_sha256 across runs. An unchanged deck may differ in output because an
   analyzer updated its rules/card data. Preserve model/rules version whenever displayed.

This avoids undocumented Moxfield endpoints, accounts, stale cached imports and brittle
scraping. It is a rerunnable conversion pipeline, not an automatic private-account pull.

### Optional browser submission on your own machine

```sh
python -m pip install playwright
python -m playwright install chromium
python collection.py run --prepared prepared_baseline --out results-arcum-r1 \
  --decks universal-computer \
  --tools podbalance powermeter brackcheck mtginsider goodbuddies scrollvault \
  --submit
```

All 14 inspected routes are configured: 13 paste/URL form adapters and one URL-encoded
adapter. The remaining 10 are explicit manual routes, not falsely advertised as automated.
Omitting --tools iterates registry; test small batches first. --decks can select subsets.
Use --manual for a visible browser and operator-assisted forms; unverified login/paid routes
remain the operator's choice. No security bypass, sign-in automation, paid submission or
private-deck upload. --allow-live-url separately permits source URL submissions, because a
URL can refer to a mutable list, not the archived snapshot. Inspect the returned deck
before approving URL results. Partner commander parsing is supported locally but multi-
commander submissions are not automated until verified on each website.

A run stores raw visible text and a receipt for each selected tool/deck, including hashes,
expected commanders, URL, timestamp, and status. Actual HTML is not executed offline and
no password/account data is stored. Browser errors/blocks are retained. Wait duration can
be increased with --wait-seconds 45; no automatic repeated retries. A raw capture is
**needs_review**, never automatically a validated bracket. Inspect result commander
(not the input textarea), 100-card count or complete list where displayed, score,
distinct rule floor/estimate, ranges, metrics, model version and caveats. Transcribe valid
results to an observation table; retain wrong commander, failures and partial results.
Some websites cannot independently confirm the exact card count and list order. Record
that uncertainty. For uninspected input formats the prepared headed text is a suggested
interchange format, not a claim that the tool accepts it.

## Reference population

ScrollVault published a version-1.3, 50-deck reference JSON (3/17/11/3/16 in B1–B5):
https://scrollvault.net/methodology/reference-decks.json
Methodology: https://scrollvault.net/methodology/validation.html
This is a biased stock-precon / community / cEDH reference set, not a sample
of the distribution of all decks. Expected labels aren't outcomes. Some lists/partners
may not pass our strict normalization; importer logs rejects. We verified the published
schema in the web source but have not downloaded and normalized all 50 in this environment.
On a network-enabled machine:
```sh
curl -fL https://scrollvault.net/methodology/reference-decks.json -o scrollvault-reference-v1.3.json
python collection.py import-reference --json scrollvault-reference-v1.3.json --out reference-2026-12-31
python collection.py prepare --manifest reference-2026-12-31/decks.csv --out prepared-reference
```
Keep the exact reference JSON and its hash; do not trust the version in its filename.
Import only metadata already published by the reference provider. If a reference source URL
is not a Moxfield deck URL, do not feed it to a Moxfield-only import tool.
The validation dataset is useful as a reference for other tools but not an independent
validation of ScrollVault itself.

Other promising sources:
- PodBalance: https://podbalance.gg/bracket-check (claims calibration from public
  self-labelled Moxfield lists, competitive decks and precons; not game win rates).
- Playgroup: https://playgroup.gg/ (logged multiplayer game aggregates, aggregated by
  commander/card; association is not causation or deck-specific performance).
- DeckCheck: https://deckcheck.co/docs/api (documented API and Threat Index; API key
  and existing deck data/credits may be necessary; not a verified public bulk scan route).
- EDH Top 16: https://edhtop16.com/ (competitive tournament data; highly selective).
- Commander Spellbook: https://commanderspellbook.com/find-my-combos/ (combo evidence
  only, not an independent strength score).

## Minimal math: don't average apples and oranges

For each approved tool metric with a monotone strength interpretation, fit a separate
empirical CDF on reference decks. If n is the number of observed reference decks, use
u=(# below + 0.5*# equal + 0.5)/(n+1), after reversing lower-is-stronger metrics.
z=Phi^-1(u). Cut at -2,-1,+1,+2 to give illustrative Gaussian masses
2.28%, 13.59%, 68.27%, 13.59%, 2.28%. These are chosen boundaries, not an empirical
discovery. The reference cohort must be representative (or weighted) of the desired
comparison population for this to have the intended meaning. We should not force the
four personal decks into five bins or pretend equal-width raw scores are Gaussian.
At small n, smoothed quantiles cannot resolve extreme tails well. The pilot deliberately
does not calculate fitted strength ranks yet.

calibrate.py takes a long-form CSV (see approved_metrics_template.csv) with columns
tool,deck,metric,value,direction,status. Rows must be explicitly approved, one per
tool/metric/deck. Supply a text file of reference deck IDs; default requires >=30 observed
references per tool/metric. Reference rows aren't scored as if held out.
```sh
python calibrate.py approved_metrics.csv reference_ids.txt
```
Result is a tentative relative metric position, not an outcome posterior or official
Wizards bracket. Do not apply to policy restriction floors/categorical bands, combo
counts interpreted naively, or unverified tool outputs. Keep multiple metrics separately
until we have real pod outcomes to estimate predictive value.

True target: multiplayer wins under a fixed protocol (three opponents drawn from a
defined reference distribution, four seats, randomization, pilots, mulligans, interaction,
draws/timeouts). Equal-strength baseline is 25%, not 50%. We ultimately need uncertainty
and opponent/pilot effects. A meaningful Arcum proxy should track two relevant activations,
including protection and targeted mulligans, not just first activation. A rank based on
checkers is a provisional surrogate for that future outcome-calibrated benchmark.

## Files
- registry.csv: checker inventory and adapter coverage, with direct source links.
- baseline/: prior four-deck data, nine new Arcum attempts, numeric component observations, and all_observations.csv (combined 33-row table).
- prepared_baseline/: 96 input payloads for the four frozen decks, normalized decks and hashes.
- collection.py: strict converter, reference importer, configurable browser collection.
- calibrate.py: optional lightweight empirical inverse-normal mapping.
- approved_metrics_template.csv: input shape for later calibration.
- test_collection.py / tests.txt: offline unit tests.
