# Checker sample and input formats

The table lists the ten services with usable ratings for all six archived decks. The linked payloads are **archived request inputs**, not provider source code or historical raw browser results. Each contains the frozen deck hash, payload hash, tool ID and format. Use the same deck revision and the specific input field(s) indicated. Never submit private lists without permission.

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
| [EDH Optimizer](https://edhoptimizer.com/) | `slash_headed` | [JSON](evidence/samples/universal-computer/edhoptimizer.json) | Select List and paste slash-headed list. |

[BrackCheck](https://brackcheck.com/) is included as an additional worked example ([JSON](evidence/samples/universal-computer/brackcheck.json)); it produced only three valid results in the original four-deck sample and was excluded from the matched panel. The three-tool experiment in README uses this partial-coverage service deliberately to demonstrate the failure/status handling.

## Wider inventory

The full [registry.csv](evidence/registry.csv) records 24 discovered tools/host/support services, including partial, blocked and unverified tools. [Long-form observations](evidence/additions/combined_observations.csv) give the archived result URLs and validation notes. A link does not imply a valid result or an endorsement.
