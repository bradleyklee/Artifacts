# Supplemental collection protocol

All observations use the frozen 100-card snapshots from the current manifest. The successful additional routes are:
- Draftsim — Commander / Deck headings; verify commander and sum quantities in the displayed all-cards table.
- EDHcheck — raw list, commander first; verify displayed 100 cards and commander, change selection only if the displayed commander is incorrect.
- Arcane Tutor — Commander / Deck headings; choose Score deck (existing-list audit, not deck generation); verify commander, 99-card mainboard and analytics verdict.
- Manaforge — Import a deck or collection, paste Commander / Deck list, Use this deck; verify 100 cards and auto floor. Record floor only, not a strength estimate.
- MTG Insider — Commander / Deck headers, check bracket; leave optional questions at defaults.
- RateMyDecks, BrackCheck, Playgroup and Iluro were also checked where applicable; incomplete/incorrect results are preserved, not counted as scores.

Inputs were verified against the frozen files before submission using the same sorted-line input fingerprint (FNV-1a over character codes); canonical deck SHA-256 is retained in every observation. All result values were transcribed from the visible UI. No raw DOM or screenshots are archived; local result links may depend on a browser session. Requests returning HTTP 429 were stopped without evasion. No account-only, paid or human-verification routes were pursued.

The current observations file contains a single verified/best reviewed attempt per tool and deck; the associated collection observations and historical evidence preserve separate attempts. The floor matrix lists explicit floors; the rating matrix lists usable reported bracket verdicts, including some policy-based estimates. These are distinct from observed four-player win rates.
