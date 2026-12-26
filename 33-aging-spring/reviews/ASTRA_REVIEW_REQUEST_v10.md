# Astra — independent review request

**Package:** When energy goes missing / does phase area collapse?, revision 10.
**Status:** draft, not independently reviewed since Claude's review of v7. This is an invitation for an independent critical reading, not a request to endorse a publication.

Please examine `paper.pdf`, `science.json`, `TECHNICAL.md`, the v7 Claude review in `reviews/Claude_v7_REVIEW.md`, the earlier guide in `reviews/v7_guide.pdf`, and `REVIEW_RESPONSE.md`. The Python figure code and test results are included so claims can be checked. README is a draft for future distribution.

## 1. Did revision 10 answer Claude's review?

Make a requirement-by-requirement table: Claude's concern → what changed → resolved, partly resolved, or unresolved → precise correction if needed. Compare v7 with the current pages, not only with our self-reported response. Recheck math and figure links, especially the sharp first moment, area coordinate change, stopping axis, release-from-rest tuning and WKB distinction. Flag any claim that needs stronger hypotheses or a corrected figure. Don't assume approval carries from v7 to v10.

**New point for review (I8–I9, pages 4–5):** The author worried that the green line implied an impossible universal stopping trajectory. Check whether the fixed-time input map, time-dependent family of stopping lines, and actual physical endpoints are now clear. Derive the endpoint scale ±R/(ω₀C) independently. Does the claim that every rest-release amplitude stops for one tuned schedule hold exactly within the stated class? Distinguish changing the energy, changing the schedule, and releasing later into the same absolute history. Check that the drawing does not imply a finite-time stationary endpoint or a collapse of canonical area.

## 2. Your own opinion of cohesion and scientific value

Read as if you were a beginning physics student, then as a researcher. Does the story lead from familiar damping to Hamiltonian area preservation, dilation, point versus line, splitting radii, and the experimentally useful circle-to-segment map? Identify where the drawings successfully drive the reasoning and where text or definitions interrupt it. Identify the most valuable distinctive contribution and what is redundant with the literature. What makes the package useful or worth distributing? Are pages 7–8 an effective optional research supplement after the model comparison? In particular, is “And… we solved radii splitting!” misleading when exact two-energy reconstruction is not an analytic prediction from k alone? Suggest a more accurate title if needed. Suggest specific local edits and omissions before proposing further pages.

## 3. Research directions: splitting radii

Please independently derive or verify M1–M8 and R1–R4 (pages 7–8). We independently reached the normalization from the phase-area discussion, then found directly relevant prior work: Husimi (1953), Deffner–Lutz (2008), Robnik–Romanovski (2006), and especially Uzdin et al. (2013). Read those sources or report access limits; check the algebraic equivalence rather than giving us an unsupported novelty claim.

- Which parts of our exact shape/energy formulas, action-coordinate generator, critical point and matrix block approximation are already known? Are there closer sources specifically on the aging limit?
- What is the best route to predicting the **asymptotic long radius, short radius and signed stopping angle from a prescribed monotone k(t)**, without fitting a function or choosing one special model? Distinguish exact finite-time reconstruction, exact asymptotic relations, numerical approximation and analytic uniform connection.
- Can the prior WKB transition-matrix method, a uniform eikonal/turning-point treatment, standard matrix block methods or perturbative RG give a controlled approximation in the singular limit ω→0? Why would it work? Pay attention to eigenvector mixing, phase accumulation, noncommutativity and the distinction between scalar turning points and generator critical points.
- Use the test that integrating only the instantaneous growing eigenvalue misses about 24% of the slow-exponential terminal radius. Compare to published Long and Leander results; do not count rediscovery as priority. Check the full coefficient vector, not just its norm. Consider constant-ratio inverse-square point collapse and inverse-fourth stationary-release roots as other falsifiers.
- Suggest the smallest genuinely informative next calculation (preferably a testable asymptotic formula or a classification with precise hypotheses). Do not propose elaborate new theory without explaining what observable it would improve.

Please return three clearly separated sections, with a short verdict, explicit mathematical corrections and sources, and a prioritized list of next actions. State limitations and distinguish literature-backed claims from new conjectures. We are not seeking a favorable answer at the expense of accuracy.
