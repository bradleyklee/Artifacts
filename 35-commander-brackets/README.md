# 35. Commander brackets

**[Read the five-page proposal](Commander_Bracket_Proposal.pdf)** · **[Rating table](evidence/revision_2026-12-31/report/ratings.csv)** · **[Rankings and standard deviations](evidence/revision_2026-12-31/report/rankings.csv)** · **[Checker inventory and input examples](TOOLS.md)**

Can an ordinal Commander bracket predict actual performance in randomized four-player pods? This experiment compares public deck checkers on six current frozen 100-card lists (five active, one historical), plus the superseded Golden Spiral snapshot. Its purpose is to measure disagreement and make the comparison replicable, not to endorse any particular checker or claim that its score is a measured win rate. The proposal discusses a Gaussian-calibrated reference library, multiplayer outcomes, posterior inference, and WotC/local-game-store deployment.

## 1. Replay the experiment offline

Python 3.10+ is sufficient; no API keys, third-party packages, or network requests are required.

```sh
cd 35-commander-brackets
python3 reproduce.py
# Optional: retain the regenerated dataset and reports in a new directory.
python3 reproduce.py --out replay
```

The replay regenerates every per-tool input for all six archived lists, builds the rating, status, native-score and ranking tables, and checks them byte-for-byte against the retained results. It also checks eleven example payloads and the frozen deck record and runs nine unit tests. It verifies both the original (88 attempted pairs, 70 usable, 10 complete checker rows) and revised (86 attempted pairs, 69 usable, 9 complete rows) tables. Only Golden Spiral was rerun in the revision.

The following means and sample standard deviations use the **same nine checkers** on all six decks. Explicit ordinal ranges are represented by their midpoint for this descriptive calculation only.

| Deck | Mean | SD | Status |
| --- | ---: | ---: | --- |
| Seedco | 3.89 | 0.33 | Active |
| Telefon Sothera | 3.67 | 0.50 | Active |
| Golden Spiral | 3.44 | 0.53 | Active |
| Complex Industries | 2.89 | 0.96 | Active |
| Universal Computer | 2.78 | 0.71 | Active |
| Hyperdrive | 3.56 | 0.53 | Historical |

### Golden Spiral revision: 2026-12-31

Eight cards were exchanged. All nine comparable checker brackets were unchanged. The old and new means on that same panel are both 3.44 (sample SD 0.53). MTG Insider did not return a fresh result, so the ten-checker means in the original report are not directly comparable to the nine-checker means above. See [revision notes and exact card changes](evidence/revision_2026-12-31/revision_notes.md), [new observations](evidence/revision_2026-12-31/observations.csv), and [current manifest](evidence/decks_current.csv).

## 2. Recollect a small sample using current tools

The archived outcomes were transcribed from reviewed live browser results collected in 2026, with some earlier observations retained. This is an independent *new* experiment, not a promise that live web services will return the historical numbers. Tool definitions, form controls, rules, data, and scoring may have changed.

Select a public deck and review the generated inputs. Here we use archived Universal Computer (Arcum Dagsson) and three different input methods. The [tool guide](TOOLS.md) links all ten common checkers and documents a manual alternative.

```sh
cd evidence
python3 collection.py prepare --manifest decks_current.csv --out prepared-example
# Inspect prepared-example/universal-computer/deck.json and payloads/*.json.
python3 -m venv .venv
. .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
# Explicit opt-in: this sends the selected public decklist to these services.
python collection.py run --prepared prepared-example --out capture-example \
  --decks universal-computer --tools edhpower podbalance brackcheck \
  --submit --wait-seconds 45
python report.py review --prepared prepared-example --results capture-example --out reviewed-example.csv
```

Open each receipt and its captured visible text. Manually fill the review CSV: observed commander, card count where reported, bracket min/max, separate floor, native power score and unit, and status. Only mark a result `valid` after verifying identity and completeness. Record partial results, wrong commanders, access restrictions, failures and ambiguous results without treating them as zeros. Do not circumvent a service's limits or account requirements.

```sh
# After manual review:
python report.py matrix --prepared prepared-example --observations reviewed-example.csv --out report-example
python additions/rankings.py --ratings report-example/ratings.csv --out report-example/rankings.csv --inactive Hyperdrive
```

The Playwright adapters are **portable, unverified end-to-end** against the live services. Original observations were collected by a separate browser process and manually reviewed. If selectors fail, use the site manually with the frozen input and log the actual result; do not invent ratings. If no matched checker or only one rating is available, an undefined mean/SD remains blank. Source-URL tools (e.g. CommanderSalt) can silently import a revised list, so require `--allow-live-url` and separately verify it is the same deck revision; do not include such results otherwise.

For new decks, adjust the manifest (see [decks_current_active.csv](evidence/decks_current_active.csv)), include explicit commander names, and rerun preparation to create a fresh content-addressed snapshot. Moxfield exports must be acquired manually. Prefer public authorized lists only.

## 3. Inspect the evidence

- [Current 86 observations](evidence/revision_2026-12-31/combined_observations.csv) and [current report](evidence/revision_2026-12-31/report/REPORT.md), [status matrix](evidence/revision_2026-12-31/report/status_matrix.csv), [power scores](evidence/revision_2026-12-31/report/power_scores.csv).
- [Original 88 observations](evidence/additions/combined_observations.csv): long-form source URLs, deck SHA-256, commander validation, reported ranges and native scores.
- [Archived six-deck report](evidence/additions/report/REPORT.md), [status matrix](evidence/additions/report/status_matrix.csv) and [power scores](evidence/additions/report/power_scores.csv).
- [Current deck versions with source links](evidence/decks_current.csv); [original versions](evidence/decks_all.csv); [four original decklists](evidence/baseline/decklists) and [two additions](evidence/additions/decklists).
- [Original four-deck regression](evidence/regression) and [additions notes](evidence/ADDITIONS.md). The previous v4/v5 documentation describes generated `prepared_*` directories; these are intentionally not duplicated here. Generate them using the corresponding manifests: `decks_all.csv`, `baseline/decks.csv`, and `additions/decks.csv`.
- [Registry](evidence/registry.csv), [collector](evidence/collection.py), [matrix builder](evidence/report.py), [summary statistics](evidence/additions/rankings.py), [calibration sketch](evidence/calibrate.py), and [report source](build_report.py). PDF generation additionally requires ReportLab and the DejaVu fonts (see paths in the source).

## Limits and proposed next experiment

The sample is tiny, correlated, and selected by one deck builder. Averaged ordinal checkers are descriptions of algorithm disagreement, **not a verified power scale**, and the SD is cross-checker disagreement, not uncertainty about true win probability. The underlying web implementations, raw historic browser DOM snapshots, and the actual multiplayer win/loss data are not included. To test predictive validity, collect randomized four-player outcomes with an explicit matchup, pilot, seat, mulligan and draw policy; then calibrate held-out predictions against a versioned reference library. The proposal's normal-percentile cutoffs and cost estimates are design assumptions, not empirical findings.

This is a ChatGPT-assisted provisional research artifact; no official Wizards of the Coast affiliation, endorsement, or independent peer review is claimed.
