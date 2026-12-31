# 35. Commander brackets

**[Read the five-page proposal](Commander_Bracket_Proposal.pdf)** · **[Rating table](evidence/current/report/ratings.csv)** · **[Rankings and standard deviations](evidence/current/report/rankings.csv)** · **[Checker directory and inputs](TOOLS.md)**

Can an ordinal Commander bracket predict actual performance in randomized four-player pods? A rules floor describes eligibility, and a goldfish turn clock describes speed under specified assumptions. Neither measures four-player win probability on its own. This study compares online deck ratings and proposes an international, performance-calibrated reference library with a separate local-game-store meta monitor.

## Results

Six frozen 100-card decklists (five active decks and one historical deck) were evaluated against available public tools. The collection contains **83 usable bracket verdicts from 15 services**, covering 105 distinct attempted tool–deck pairs. Eleven checkers returned usable verdicts for all six decks; an additional five explicit Manaforge floors are retained separately.

The means and sample standard deviations below use the same eleven checkers for each deck. Explicit ordinal ranges are represented by their midpoint for this descriptive calculation only.

| Deck | Mean | SD | Status |
| --- | ---: | ---: | --- |
| Seedco | 3.82 | 0.40 | Active |
| Telefon Sothera | 3.55 | 0.52 | Active |
| Golden Spiral | 3.36 | 0.50 | Active |
| Complex Industries | 2.73 | 0.93 | Active |
| Universal Computer | 2.64 | 0.71 | Active |
| Hyperdrive | 3.27 | 0.79 | Historical |

The [full checker-by-deck matrix](evidence/current/report/ratings.csv), [reviewed status matrix](evidence/current/report/status_matrix.csv), [explicit floors](evidence/current/report/floor_scores.csv), and [native power scores](evidence/current/report/power_scores.csv) preserve different kinds of information instead of converting everything to a single score. Means and SD describe ratings and disagreement, not a calibrated strength scale.

## Reproduce the experiment

Python 3.10+ is sufficient for the offline replay; no API keys, third-party packages, or network requests are required.

```sh
cd 35-commander-brackets
python3 reproduce.py
# Or keep regenerated inputs and tables in a fresh directory:
python3 reproduce.py --out replay
```

This regenerates the checker-specific inputs from the frozen lists, validates deck hashes and commander identity, reconstructs the current matrix and statistics, verifies all saved report files byte-for-byte, and runs the regression tests. Earlier observations and snapshots remain available as audit evidence, with their own separately verified reports.

### Run a new live collection

The archived values are reviewed observations, not a guarantee of today's provider results. Provider rules, data, models and interface selectors may change. Use the [current manifest](evidence/decks_current.csv) or supply a new manifest with explicit commander metadata.

```sh
cd evidence
python3 collection.py prepare --manifest decks_current.csv --out prepared-example
# Inspect the deck.json and payloads/*.json files for every deck.
python3 -m venv .venv
. .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
# Explicit opt-in: sends the selected public lists to third parties.
python collection.py run --prepared prepared-example --out capture-example \
  --tools edhpower podbalance draftsim edhcheck arcane_tutor \
  --submit --wait-seconds 45
python report.py review --prepared prepared-example --results capture-example --out reviewed-example.csv
```

Review captured visible text and the result URL. Record the observed commander, card count where reported, actual bracket or range, separate rules floor, native score/unit, and a status. Mark a result `valid` only after checking identity and completeness. Preserve wrong-commander, partial, floor-only, error and no-result records; do not treat them as zero. If a checker displays a floor only, keep it in that field and record `floor_only`.

```sh
python report.py matrix --prepared prepared-example --observations reviewed-example.csv --out report-example
python additions/rankings.py --ratings report-example/ratings.csv --out report-example/rankings.csv --inactive Hyperdrive
python current/floor_table.py --observations reviewed-example.csv --ratings report-example/ratings.csv --out report-example/floor_scores.csv
```

The [tool guide](TOOLS.md) documents input formats and manual alternatives. The portable Playwright adapters are not all verified end-to-end against the live sites; results here were collected through a separately reviewed browser workflow. Use only public authorized lists, stop on access restrictions or rate limits, and log failures without guessing scores. Mutable source-URL tools require `--allow-live-url` and separate verification of the imported deck revision. Moxfield exports are acquired manually.

## Evidence and code

- [Deck manifest and source links](evidence/decks_current.csv), [active roster](evidence/decks_current_active.csv), and frozen lists.
- [Long-form observations](evidence/current/observations.csv): deck hashes, commander validation, ranges, floors, native scores, review notes and source URLs.
- [Current report](evidence/current/report/REPORT.md) and [collection protocol](evidence/current/collection_protocol.md).
- [Tool registry](evidence/registry.csv), [frozen example inputs](evidence/samples/universal-computer), [collector](evidence/collection.py), [matrix builder](evidence/report.py), [summary statistics](evidence/additions/rankings.py), [calibration sketch](evidence/calibrate.py), and [PDF source](build_report.py).
- [Historical evidence](evidence): retained deck snapshots and observations. Generate unbundled prepared inputs from the corresponding manifests.

## Proposed standard and limits

Curate a representative, versioned reference library; measure outcomes in randomized four-player pods with a consistent game protocol; use checker scores, combo and turn-clock features as predictive evidence; then calibrate posterior performance percentiles to a fixed bracket scale. A Gaussian-percentile mapping is a design convention, not an assumption that raw win rates are normally distributed. A local store can compare its opt-in active-deck roster and observed performance against the fixed standard and invite players to fill underrepresented brackets without re-binning its own roster.

The small, single-owner deck sample and correlated ordinal algorithms cannot establish predictive validity. No multiplayer outcomes or independently validated simulations were collected. Underlying provider implementations and historical raw browser snapshots are not included, and the planning estimates in the proposal are illustrative, not quotations. This ChatGPT-assisted research artifact claims no official Wizards of the Coast affiliation or endorsement.
