# Path to the eventual artifact

## First milestone: verified ratings table

The frozen four-deck regression is the current milestone. Hyperdrive is intentionally retained only as a historical test; do not include it in the next active collection if the owner drops it. Create a fresh Moxfield manifest after revisions and add the two newer exports. Keep stable IDs on revisions, new IDs for new decks, and never merge results across different canonical hashes.

## Proposal to Wizards of the Coast (draft outline, not an official standard)

1. Establish a versioned international reference library across archetypes, commanders, play styles, regions and budget levels. Sample combinations that are difficult to assess (e.g., commander-facilitated multi-card combo lines and four-player damage), not simply card rarity or expensive staples. Publish exact lists, sampling design, test protocol, revision history, rule floor and reproducible results.
2. Run rated four-player pods using a documented seat/pilot/randomization/mulligan protocol. Rotate opponents and seats; record wins, draws, early exits, games completed and sampling uncertainty. Relative strength depends on opponent composition and pilot strategy, so the comparison distribution must be fixed and versioned. Rather than assuming pairwise data generalizes to multiplayer, estimate outcomes in representative pods.
3. Estimate out-of-sample relative win performance against the reference distribution. Use percentile-to-normal transformation only as a **calibration convention**. Suggested brackets at z = -2,-1,+1,+2 have 2.28%,13.59%,68.27%,13.59%,2.28% reference masses. Report ranges and uncertainty; do not assert a naturally Gaussian win-rate distribution. Keep official policy and game-intent restrictions distinct from measured strength.
4. Existing checker scores, combo evidence and simulated turn metrics are inexpensive features for a provisional model; validate on held-out multiplayer outcomes rather than use checker consensus as truth. ScrollVault's public 50-list cohort is a starting source, not an independent, representative or win-validated sample.

## Local game-store live meta

Maintain an opt-in, versioned roster of actual active decklists (one deck-version per item; distinguish inventory from frequency-weighted attendance). Assign every deck using **the same fixed international standard**, keeping local empirical performance as a separate secondary measure. Publish counts by bracket, uncertainty, and expected demand/attendance. A store can compare the local histogram to a chosen target and ask for additional decks in underrepresented ranges, suggest appropriate tables or offer deck-building help. Do not forcibly re-bin the local roster to look Gaussian: that would erase exactly the information the store wants. If the community wants a different distribution, change the target, not the measurements. Update the local histogram as players opt in and decks are updated; preserve past snapshots. A local meta tool is separate from the international calibration tool.

This is a design sketch; actual reference sampling/controlled game data/model fitting and publication are later milestones.
