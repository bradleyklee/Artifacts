# Checker sample and input formats

The table lists public checker routes and representative inputs. Eleven services have usable verdicts for all six decks; other services have incomplete coverage or report a floor only. The linked payloads are **archived request inputs**, not provider source code or historical raw browser results. Each contains the frozen deck hash, payload hash, tool ID and format. Use the same deck revision and the specific input field(s) indicated. Never submit private lists without permission.

| Service | Registry format | Frozen Arcum example | Input route |
|---|---|---|---|
| [EDH Power Level](https://edhpowerlevel.com/) | `url_encoded` | [JSON](evidence/samples/universal-computer/edhpower.json) | Use the encoded URL, expanding quantities to exactly 100 card rows. |
| [ScryCheck](https://scrycheck.com/) | `headed` | [JSON](evidence/samples/universal-computer/scrycheck.json) | Select Paste list, enter the 99-card mainboard and select commander autocomplete. |
| [CommanderSalt](https://commandersalt.com/) | `source_url` | [JSON](evidence/samples/universal-computer/salt.json) | Public Moxfield URL only; verify unchanged deck, opt in to mutable source. |
| [ArcMind](https://arcmind.cards/) | `headed` | [JSON](evidence/samples/universal-computer/arcmind.json) | Paste headed list, confirm commander and deck result. |
| [PodBalance](https://podbalance.gg/bracket-check) | `split` | [JSON](evidence/samples/universal-computer/podbalance.json) | Paste list and separate commander field. |
| [Commander Power Meter](https://commanderpowermeter.com/analyze) | `slash_headed` | [JSON](evidence/samples/universal-computer/powermeter.json) | Paste slash-headed list. |
| [MTG Insider](https://mtginsider.com/commander-bracket-calculator/) | `slash_headed` | [JSON](evidence/samples/universal-computer/mtginsider.json) | Paste slash-headed list; retain optional questionnaire defaults. |
| [Good Buddies](https://goodbuddiesgames.com/checker/) | `split` | [JSON](evidence/samples/universal-computer/goodbuddies.json) | Paste list and separate commander field. |
| [ScrollVault](https://scrollvault.net/tools/commander-bracket/) | `split` | [JSON](evidence/samples/universal-computer/scrollvault.json) | Paste list and required commander field. |
| [Draftsim](https://draftsim.com/edh-power-level/) | `headed` | [JSON](evidence/samples/universal-computer/draftsim.json) | Paste Commander/Deck headings; check commander and total quantities in returned card table. |
| [EDH Optimizer](https://edhoptimizer.com/) | `slash_headed` | [JSON](evidence/samples/universal-computer/edhoptimizer.json) | Select List and paste slash-headed list. |

## Additional and incomplete coverage

| Service | Registry format | Frozen Arcum example | Input route |
|---|---|---|---|
| [EDHcheck](https://edhcheck.com/) | `commander_first` | [JSON](evidence/samples/universal-computer/edhcheck.json) | Raw list with commander first; verify the displayed commander and 100 cards. |
| [Arcane Tutor](https://arcanetutor.com/edh-power-level-calculator) | `headed` | [JSON](evidence/samples/universal-computer/arcane_tutor.json) | Paste existing deck (Commander/Deck), select Score deck, not deck generation; verify analytics identity and 99-card mainboard. |
| [BrackCheck](https://brackcheck.com/) | `slash_headed` | [JSON](evidence/samples/universal-computer/brackcheck.json) | Use Paste list or a verified live Moxfield URL; do not score a pending analysis. |
| [Manaforge](https://manaforge.site/) | `headed` | [JSON](evidence/samples/universal-computer/manaforge.json) | Import existing list, Use this deck; preserve the explicit floor separately. |

MTG Insider accepts both plain Commander/Deck headers and slash-headed lists. For mutable-link tools, verify the returned list against the frozen input. Do not accept wrong commanders, missing cards, stale lists, partial combo analysis, or generic example results.

## Wider inventory

The full [registry.csv](evidence/registry.csv) records 24 discovered tools/host/support services, including partial, blocked and unverified tools. [Long-form observations](evidence/current/observations.csv) give the archived result URLs and validation notes. A link does not imply a valid result or an endorsement.
