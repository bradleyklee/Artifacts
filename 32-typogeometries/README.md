# 32. Typogeometries — Six leafs binary tree

**Status:** experimental physical construction; exact finite enumeration independently cross-checked computationally. Physical fit, color availability, balance, and Lean formalization are not verified.

[Illustrated nine-page building manual](Typogeometries_Bonsai_B_Illustrated_Build_Manual.pdf)

Four ordered binary branch constructors are encoded by card suits:

| Symbol | Suit | Constructor |
|---|---|---|
| H | Heart | (1,+) |
| C | Club | (+,+) |
| S | Spade | (1,1) |
| D | Diamond | (+,1) |

A capped terminal is 1; an open terminal is +. Starting with one branch unit, add one new unit at an open terminal or around the current root using one of the new unit's open terminals. Never disconnect an aggregate or swap left and right. The fixed target is `(1,((1,1),((1,1),1)))`. The five unit symbols are H,C,S,D,S; there are 60 distinct orders.

## Reproduce

Run from this directory, using Python 3.11+ (the mathematical smoke check requires only the standard library):

```sh
make smoke
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
make rebuild
```

Rebuilding the PDF requires Blender 4.3.2 (tested version) with a functioning headless Workbench renderer and bundled NumPy. The numerical research search scripts additionally need SciPy available to Blender's Python. Rebuild uses frozen CAD poses in asym_results.json and the original fixed cover PNG. It does not rerun the experimental pose search or regenerate the cover. Different Blender versions, graphics drivers and PDF libraries may produce different binary output; the stored PDF is the release artifact. The cached render PNGs are reproducible intermediates and intentionally excluded.

## Mathematics and verification

The target nodes form the path/fork tree with edges H-C, C-S_left, C-D, D-S_right. A legal construction reaching this target must have connected prefixes: joins cannot be detached. Conversely, every such connected order can construct the target, because a new node adjacent to the aggregate has exactly one edge into it; this edge either attaches at an open terminal or wraps the aggregate's root. Treating a vertex as the first node orients the tree away from it. Its connected orders are precisely its ancestor-before-descendant orders. Recursive interleaving gives the rooted-tree hook-length count 5! / product of rooted subtree sizes. For H, C, S_left, D, S_right these counts are 3, 12, 3, 8, 2.

There are 28 orders with all target vertices distinguished. In the quotient forgetting which spade is which, 8 suit words have two preimages and 12 have one, yielding 20 distinct valid words. The executable check calculates the fibers individually, exhaustively explores all possible symbolic attachment paths, verifies equality of the two resulting sets, and checks the formula for each starting vertex. See enumerate.py and enumeration.json. The page 8 answer key is grouped H/C/S/D (2/8/5/5).

## Files and provenance

- `aggregate.py`: original recursive physical assembly constructor.
- `stand.py`, `compact.py`, `asym.py`: exploratory stand, convex hull, compactness, and pose searches, preserving the original dependency chain and seeded numerical studies. These older scripts use textual prefix imports and were not rerun during packaging.
- `render.py`, `asym_render.py`, `bonsai_views.py`, `fetch_*.py`: historical geometry extraction, renders and LDraw acquisition scripts. These are preserved for transparency, not necessary to replay the canonical PDF.
- `Typogeometries*.mpd`: original CAD assemblies; open in compatible LDraw software. Our selected model is Bonsai_B in Typogeometries_Asymmetric_Bonsais.mpd.
- `asym_results.json`: frozen poses for all four asymmetrical trees, including approximate collision observations. Not a structural certificate.
- `bbook.py`: deterministic layout, exact rendered view selection, source of the booklet.
- `toon_renders/render_toon.py` and `manifest.json`: original CAD mesh-to-toon pipeline and all render jobs.
- `generated_images/`: fixed generated cover artwork. It is not a CAD render and cannot be reproduced deterministically from the retained code.
- `ldraw/`: 66 original definitions, with original license headers and attribution notice.
- `fonts/`: DejaVu and Playfair Display, including their third-party notices.
- `construction.ipynb`: new executable demonstration notebook for this artifact, not an original transcript.
- `REVIEW.md`: disposition of independent review.
- `FromClaude/`: Claude’s original pasted comment and the unmodified, uncompiled Lean draft; its 20-word answer key was checked against our enumeration.

The original pose optimization was exploratory: it rewards upward growth and compact convex hull, penalizing possible intersections and approximate center-of-mass displacement. Neither those scores nor this booklet establish physical stability.

The original code and educational design are published as part of the Artifacts repository; no additional blanket license is asserted here. The third-party geometry and fonts retain their own licenses. LEGO is a trademark of its owner; this is an independent experiment, not an official set.

## Rebuild audit

On 2026-12-24, a clean copy of the distributable source was rebuilt from scratch using Blender 4.3.2 and the pinned Python packages, with no cached images. All 41 render jobs regenerated and the final 9-page PDF was byte-for-byte identical to the retained release (SHA-256 `36f1b8cc34cafc907019c62fb84420ac35a6f0fddb3f7fa6e7ef710b8eb907e6`). The mathematical and geometry smoke check passed. This is a witnessed result for this environment, not a promise of identical GPU rendering across platforms.
