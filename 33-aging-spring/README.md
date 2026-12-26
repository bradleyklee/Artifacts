# When energy goes missing
## Does phase area collapse?

### [Read the illustrated paper (PDF) →](paper.pdf)

What happens when a spring loses mechanical energy without friction? A canonical phase-space patch keeps its area; change the ruler to `X = ωq` and it can shrink. A circle of starting conditions may become a line, not a point. The guide follows that geometry until a reader can predict which starts leave the spring with a terminal velocity, and which start-at-rest experiments can be tuned to stop.

**Artifact 33 • Revision 11 • 26 December 2026.** An illustrated guide and reproducible research supplement developed by Bradley Klee with ChatGPT (Sol and Astra), with separate Claude and Astra AI reviews. The first eight pages develop the mechanics, phase geometry, I/O map, examples and exact radius reconstruction. Page 9 is an optional research appendix about a convergent correction expansion. The artifact is released for scrutiny. It has not undergone human peer review or formal verification.

For a fixed starting time and a stiffness schedule in the finite-first-moment class, the green stopping line is a line of **initial conditions**, not an orbit. Its nonzero states approach finite nonzero physical displacements with zero velocity; the dilation hides all of them at the origin. On the initial circle the two stopping states reach q∞=±R/(ω₀C). Tuning the schedule can align this line with the rest-release axis for every energy, whereas shifting the absolute release time generally changes it. In the tuned inverse-fourth example, a rest release approaches −4.60334 times its starting displacement; a nonzero initial velocity leaves −0.217234 times that velocity. The same release-relative schedule must be reset for each run. These are ideal-model results, with a timing-tolerance calculation in the notes.

### What this contributes

Existing analyses solve much of the hard asymptotic mathematics. Our emphasis is different: graph-led explanation, a consistent coordinate choice, the exact area and radius-product laws, and a laboratory-facing geometric map. The matrix supplement asks how much of that map can be predicted without model-specific special functions. It supplies a standard determinant-preserving transfer approximation and an explicit counterexample to one naive instantaneous-eigenvalue prediction. The research appendix adds an all-orders Volterra correction about piecewise exact WKB references, with an analytic factorial error bound on the surviving radius and stopping angle. Four corrections reproduce the exponential benchmark’s terminal vector to about 6×10⁻¹⁰ in floating-point arithmetic. The ordered-integral machinery is established (see [Baake–Schlägel](https://arxiv.org/abs/1011.1775)); its efficiency and novelty relative to aging-specific connection formulas remain open. No new RG theory or priority claim is made.

| Prior work | Relevance | Our emphasis |
|---|---|---|
| Cheng & Wu, [An Aging Spring (1970)](https://doi.org/10.1002/sapm1970492183) | Classical exponential model and exact solution | Draw the phase ensembles and project their terminal velocities. Full original not inspected; attribution checked bibliographically. |
| [Strogatz, Lecture 24](https://www.youtube.com/watch?v=0aOGndPFnEU) | Adiabatic invariance, its failure, and aging spring challenge | Make the loss of the circular energy picture visible. |
| Krisner & Troy, [New insights (2026)](https://doi.org/10.3934/dcds.2025102) | Stretched exponentials, oscillations, late no-return and bounded solutions | Present a common geometric comparison and distinguish phase budget from crossing count. |
| [Long, Papers I–IV](https://github.com/long-mathematics/aging-oscillators) | General connection formulae, resonance, sharp first moment, coupled systems | Explain the scalar circle-to-line map and its restrictions. The repository describes its AI-generated manuscripts as not individually human-verified. |
| [Leander](https://github.com/coreyman317/aging-spring/blob/main/aging-spring.txt) | RG, Bessel matching, last crossings and terminal speed | Complement asymptotic matching with a determinant-preserving matrix picture. |
| [Husimi (1953)](https://doi.org/10.1143/ptp/9.4.381) and [Deffner–Lutz (2008)](https://doi.org/10.1103/PhysRevE.77.021128) | Nonadiabaticity parameter Q* for arbitrary frequency changes | Our normalized shape trace is exactly Q*, not a new invariant. |
| [Robnik–Romanovski (2006)](https://arxiv.org/abs/nlin/0608004) | Equal-energy classical ensemble, mean/variance identity, all-orders WKB and transition matrix | Derive extrema graphically and connect the singular late-time endpoint to an experiment. |
| [Uzdin et al. (2013)](https://doi.org/10.1103/PhysRevA.88.022505) | The same normalized moment system, critical spectrum, constant-ratio model and damping analogy | Explicitly distinguish shape splitting from collapse to a finite segment. |
| [bolverk](https://github.com/bolverk/aging-spring-renormalisation) | RG notebooks and reported Lean verification | Provide beginner-first cartoons, derivations and testable hypotheses in JSON and reproducible figures. Their formalization was not rebuilt. |

### Files

- [paper.pdf](paper.pdf): nine pages, including an optional appendix; intended for beginners as well as researchers.
- `science.json`: assumptions, claim IDs, proof sketches, page content, citations, testable results.
- `TECHNICAL.md`: derivations, hypotheses and limits; exact eigenvalue problem, exact inverse-square test, controlled scale blocks, WKB mode mixing, late crossing bounds.
- `figures/matrix_radius.pdf`: four-panel supplemental radius comparison.
- `figures.json` and `figures/`: linked diagrams and records (vector PDFs/SVGs for guide).
- `astra_radius_check.py`, `astra_checks.json`: reference-mismatch series and independent numerical control for tuned stationary release.
- `make_figures.py`, `matrix_method.py`, `matrix_radius_figure.py`, `build.py`: numerical experiments, vector figures, and compiler.
- `numeric_checks.json`, `matrix_checks.json`, `model_stats.json`: reproducible sanity checks; numerical rather than formal certification.
- `reviews/`: original Claude v7 and Astra v10 reports, the v7 guide and review requests. `REVIEW_RESPONSE.md` documents the changes.
- `ROADMAP.md`: remaining theoretical and lab work.

### Rebuild

Python 3.10+ with NumPy, SciPy, Matplotlib, Pillow, ReportLab and PyMuPDF. Fonts: DejaVu Serif/Sans, Playfair Display bold if available (otherwise DejaVu Serif Bold), STIX math. The document uses STIX rather than AMS Euler because a working Euler package was unavailable. Equations are high-resolution raster, other text and graphs are vector.

```sh
python matrix_method.py
python astra_radius_check.py
python make_figures.py
python matrix_radius_figure.py
python build.py
```

The guide assumes one degree of freedom, constant mass, positive nonincreasing stiffness, no forcing and no viscous friction in the aging model. Smoothness for WKB is specified in the notes. A finite nonzero terminal line is not guaranteed by monotonicity alone. No origin-stopping nontrivial states exist under these assumptions. The late-time classification outside the finite-first-moment class remains unfinished.
