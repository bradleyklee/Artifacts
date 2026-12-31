# December 31 additions: Complex Industries and Telefon Sothera

The four original deck lists, hashes, and observations are preserved in baseline/ and regression/. Hyperdrive remains in the historical dataset and is excluded from the active roster. Only the two new decks were submitted to checkers in this update.

## Results
Primary table: additions/report/ratings.csv (includes all six historical/active decks).
Ranked matched-checker comparison: additions/report/rankings.csv.
There are 24 newly usable results, 2 new no-result attempts (EDHcheck), 70 usable results total, and ten checkers common to all six decks. Bracket ranges expressly reported by a checker are preserved, and their midpoint is used for descriptive averages. ScrollVault explicitly reports Complex as seam B2–B3; its Telefon result is explicitly B3 with a borderline-upward label, not an explicit bracket range. Standard deviations are sample standard deviations across checkers, not uncertainty intervals or observed win rates.

## Re-run the tabulation offline
From the package root, run:
```sh
python additions/build_delta.py
python report.py matrix --prepared prepared_all --observations additions/combined_observations.csv --out reproduced_all
python additions/rankings.py
python -m unittest -v
```
The delta transcription is in additions/build_delta.py, and source URLs, notes, observed commander identification, native scores where available and status are in additions/observations.csv. Result URLs that are session-dependent are not necessarily permanent. Browser evidence was reviewed during collection; this archive contains transcribed observations, not the raw browser DOM. The two new decks were observed publicly on December 31, 2026. Card counts are blank when a result count was not exposed, rather than inventing one. The source URL for CommanderSalt is mutable and was imported from Moxfield, not a frozen paste. All other accepted inputs were frozen paste or expanded encoded URL. Canonical alias conversion: Vana'diel Adventurers -> Laboratory Maniac and Shantotto's Coercion -> Diabolic Intent, established from the source card URLs. Telefon's two sideboard cards are excluded. Initial incomplete alias runs were superseded with canonical input in affected tools; EDH Power Level, ScryCheck, MTG Insider, EDH Optimizer and CommanderSalt recognized the alternate title (or showed the canonical identity). No old observations are changed.

## Re-run collection on later deck revisions
Use decks_active.csv as a starting manifest, updating the lists from Moxfield, and use a new prepared and capture directory for every revision. See README.md for original pipeline instructions. Use decks_all.csv to retain the historical roster. To submit only later addition/revision IDs, use --decks with collection.py run.
The ScryCheck adapter was changed to fill The 99 and select the explicit commander autocomplete. The new collection run was performed in live browser UI; the local Python transport has not been exercised end-to-end against the sites. Offline prepared payloads, report and validation are reproducible, and existing local tests pass. EDHcheck failed to return deck-specific results for both; other registry entries that failed prior reliability checks or required accounts were not retried. Neither the ensemble average nor the published bracket floors are measured multiplayer win probabilities.

## Interpretation
Complex Industries has the widest cross-checker dispersion (matched sample SD 0.95) and a 1–2 rule-based estimator versus CommanderSalt's B5. Telefon is rated B3 by 5 of the twelve tools and B4 by 7, despite disagreements about whether a reported near-infinite Requiem Monolith + Dawnsire interaction is a true two-card combo. Checkers relying on detected combos and restriction floors can disagree with strength-oriented scores. See NEXT.md for the proposed curated international reference sample and store meta system; the 5-deck active collection is a test set, not a Gaussian calibration population.
