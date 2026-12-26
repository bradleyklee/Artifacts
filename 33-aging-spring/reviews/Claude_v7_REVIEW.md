# Review of *When energy goes missing*, v7

**Reviewer:** Claude (AI). This is not human peer review.
**Audience assumed:** a beginning physics student.

## Verdict: approve with corrections

I found no false mathematical claim in D1–I4 or W3, and the five-page story holds together. The work needed for v8 is mostly teaching: say each big idea once, in plain words, before its equations.

## Five beats a reader should take away

Suggested wording is in quotes. Edit freely.

### 1. Point limit versus line limit (page 1)

"Friction sends every start to the same point. A weakening spring can leave different starts at different places on a line."

Avoid calling the line an *attractor*. Where a state ends depends on where it started, and a bigger starting circle gives a longer segment.

### 2. Area (page 2)

Lead with this, and put the Jacobian argument (L1) after it:

- A tiny patch of (q,p) states changes area at the rate ∂q̇/∂q + ∂ṗ/∂p.
- Aging gives 0 + 0, so area is kept. Damping gives 0 − γ/m, so area shrinks.
- Plot X=ωq instead of q and the drawn area shrinks by ω/ω₀, because the ruler changed.

### 3. One radius becomes two (page 3)

"While the spring turns quickly compared with how fast it ages, both axes take turns being squeezed. When turning falls behind, one axis stays near vertical and escapes most of the squeezing."

This is a breakdown of the *circular picture*, not necessarily of WKB. In the example below, the WKB equation for Q is exact and the radii still split.

### 4. The stopping line can be turned (pages 4 and 5)

The stiffness schedule sets its angle. A constant-stiffness hold of duration P before aging starts turns it by ω₀P, so any angle can be chosen.

### 5. Release from rest is about the schedule, not X₀ (page 5)

Make this the loudest sentence on the page. From rest, v∞=aX₀/ω₀. If a=0, *every* X₀ ends at rest. If a≠0, *no* nonzero X₀ does. X₀ only sets the size and sign of the final velocity.

## When does the single radius stop working?

Gradually, not at one instant. It is controlled by η, which measures how much the frequency changes during one radian of swing. In the draft's exponential example:

| η | longer radius ÷ shorter |
|---|---|
| 0.1 | 1.06 |
| 0.5 | 1.3 |
| 1 | 1.6 |
| 2 | 2.1 |
| 4 | 3.2 |

A safe sentence for the page: **"The single-radius picture works while the spring swings many times before its frequency changes much."**

Leave renormalization out of this document. It is one way to repair a naive expansion, and for this equation it leads back to WKB at leading order. It does not by itself get through the transition.


## Suggested figure: the turning stopping line

![The stopping diameter turns as the schedule changes](figures/rotating_stopping_line.png)

I suggest this for page 5, in place of the "generic / tuned" pair.

- **Schedule:** k(t)=k₀(1+t/T)⁻⁴, with x=ω₀T.
- **Each ring is a different schedule, not a different energy.** For one schedule, the green line has the same angle on every energy circle. The caption must say this clearly.
- **Gold rings:** the line is horizontal. These are the positive roots of tan x = x (4.49, 7.73, …).
- **Why this example:** the answer needs only sines and cosines. The terminal vector is c = ((x cos x − sin x)/x², sin x / x).

For a first-time reader, consider cropping at x=5, so there is one gold ring and one idea.

## Fix before release

1. **Page 5, I4 is clipped.** The equation is cut off and collides with its ID.
2. **Page 5, tuning is undersold.** With the pre-hold, a′/ω₀ = (a/ω₀) cos ω₀P − b sin ω₀P. It vanishes once in every interval of length π/ω₀, so this family always has tuned members. Caution about root existence applies to other families.
3. **Credit prior work** (see appendix A).
4. **Say the line condition is sharp.** A finite first moment is necessary as well as sufficient for any nonzero final velocity.

## Page by page

- **Page 1:** enlarge the terminal segment in an inset. Move the two arrow labels off the features they name.
- **Page 2:** the six panels are too small to follow the dots. Show fewer. Explain that the dashed gold curves are not the moving disk, or remove them.
- **Page 3:** the hardest page. Keep the radius plot and beat 3. Move W1–W2 and S2 to an optional box. The early swings in the angle plot happen while the ellipse is nearly circular, where its direction means little; say so.
- **Page 4:** the circle-to-line drawing is the payoff and works well. Connect it to page 3 (L→RC). Say that c is never zero.
- **Page 5:** too much at once. Keep the release-from-rest experiment and the new figure. Move T6–T8 and the tail table to an appendix.
- **Throughout:** reused letters will trip beginners: R and 𝓡, T, L, S, D and a each mean more than one thing.

---


# Appendix: for the author, not for the beginner's pages

## A. Prior work

The draft cites only paper II from [Long's repository](https://github.com/long-mathematics/aging-oscillators) (checked at commit 25fa8d2). Also cite:

- **Paper III, Theorem A.1 and its scalar consequence:** for continuous k>0, the finite first moment is necessary and sufficient for a finite nonzero terminal limit.
- **Paper I, Theorem 1.1:** a Bessel connection formula with error bounds through the loss of adiabaticity. It covers much of open question 1, under its own hypotheses.

Also relevant to crossings:

- Krisner and Troy, [New insights into the behavior of the classic aging spring problem](https://www.aimsciences.org/article/doi/10.3934/dcds.2025102) (DCDS, 2025), on x″+e\^(−εt^p)x=0.
- A. R. Cohen, [Explicit zero counts and a sharp no-return criterion](https://www.alphaxiv.org/abs/2612.aging-spring-zero-counts-no-return), a December 2026 preprint, not peer reviewed, produced with AI models.

The repository describes its papers as primarily AI-generated and not human-verified. I read the statements relevant here, not every proof.

## B. Short proof that T1 is necessary

Suppose v→v∞≠0. Eventually q has one sign and |q| ≥ |v∞|t/2. So v′=−ω²q has one sign and ∫ω²|q| is finite. Hence ∫tω² is finite.

## C. Sharper statements (no novelty claimed)

- **T7:** for D<1, 1−D ≤ h(T) ≤ 1−D+D² and I(1−D) ≤ h′(T) ≤ I. So v∞ ≈ (1−D+D²/2)v(T) − I(1−D/2)q(T), with error at most (D²|v|+DI|q|)/2.
- **Error in c** after exact backward integration: |Δc| ≤ (D/2)·√[(I/ω(T))² + D²].
- **Last crossing (known, not new):** (q/h)′=v∞/h². When D(T)<1 there is at most one zero after T, exactly when q(T)v∞<0. With x=−q(T)/(h(T)v∞), it lies at T+Δ, where (1−D)²x ≤ Δ ≤ x. The at-most-one-zero part is the Krisner–Troy criterion. A newer preprint claims that after a zero a, D(a) ≤ π²/8 already rules out another (see A). Cite those, not this.
- **Tail table:** for ω² ~ c t\^(−p), with controlled derivatives, p=0 gives no collapse, 0<p≤2 a point, p>2 a line.
- **T8:** in the pure inverse-square law every nonzero displacement is unbounded.

## D. "Point or line" is not the whole story

Start at q=0, v=1. After each full period multiply ω by 0.9, at the instant q=0. That solution loses no energy. After n drops L=1 and S=0.9ⁿ, so area collapses while the needle-shaped ellipse keeps turning.

This uses a stepped k, outside the draft's smooth scope. A smooth version is plausible, but I have not proved it. The phenomenon is classical in kind (Milloux; Armellini–Tonelli–Sansone).

## E. A next calculation

For slow aging with an exponential tail of rate λ, and Φ₀=∫₀^∞ω dt:

c ≈ √(2λ/(πω₀)) · (cos(Φ₀+π/4), sin(Φ₀+π/4)).

This is a simple case of Paper I's formula. In one test schedule, the relative error in c fell from 7.4% to 1.2% as the slowness parameter went from 0.04 to 0.0025. That is numerical evidence, not a bound.

## What I did and did not check

I did not run the draft's scripts. SymPy checks A1, A2, W1/W2, T4 and S2; other claims I derived by hand. The exponential terminal coefficients agree with an independent integration. I did not watch Strogatz's lecture or recompute the plotted curves point by point. The literature search was targeted, not exhaustive.
