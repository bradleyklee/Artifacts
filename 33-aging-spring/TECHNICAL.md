# Technical notes for revision 11

**Status:** working mathematical notes, not an independent proof certification. The public teaching story is in the nine-page PDF. IDs refer to `science.json`. This supplement deliberately separates exact results, a numerical approximation, and proposed future work. All k are prescribed, positive and nonincreasing; smoothness applies where derivatives are taken. Monotonicity alone is not a terminal-line theorem.

## 1. The exact matrix problem (M1–M4, M7)

Let ω=sqrt(k/m), X=ωq, v=dq/dt, and g=−d(log ω)/dt. For the initially equal-energy disk in (X,v), let R=sqrt(2E₀/m). The physical equation q''+ω²q=0 gives

```text
z_phys = (X,v)^T
z_phys' = A z_phys
A = [−g,  ω]
    [−ω,  0]
M' = A M, M(0)=I, det M = ω/ω₀.
```

M carries the initial disk to an ellipse. Its two principal radii are R times its singular values. Its exact area is πR²ω/ω₀, even when it is very thin. Define r_A=R sqrt(ω/ω₀) and remove this common length scale:

```text
N = sqrt(ω₀/ω) M, det N=1
N' = B N
B = [−g/2,  ω]
    [  −ω, g/2]
L,S = r_A sqrt(eigenvalues(N N^T)).
```

This is an exact positive-definite eigenproblem, rather than an assumed pair of WKB radii. B²=(g²/4−ω²)I, so its instantaneous eigenvalues are ±sqrt(g²/4−ω²). They are imaginary for η=g/ω<2, coalesce at 2, and become real for η>2. At coalescence B is a nonzero nilpotent when ω>0. The generator is generally nonnormal, and its eigenvalues are not the radii.

A closed, three-variable linear evolution computes the **actual** radii without propagating every trajectory. Define G=N N^T=[[z−d,f],[f,z+d]]. Then

```text
z' = g d
d' = g z − 2ω f
f' = 2ω d
(z,d,f)(0)=(1,0,0).
z²−d²−f²=1.
λ± = z ± sqrt(z²−1).
σ = (arcosh z)/2.
L = r_A exp(+σ), S = r_A exp(−σ).
```

Indeed G'=BG+GB^T. Its determinant is one; diagonalization yields the last three equations. The 3×3 coefficient matrix has local eigenvalues 0, ±sqrt(g²−4ω²). This is a small exact shape-evolution system plus a symmetric eigenproblem. If only radii are needed, propagate it; if lab initial phases are needed, retain M itself (G loses the right singular-vector orientation). For numerical extreme squeezing, avoid subtracting nearly equal numbers; S=r_A²/L.

The physical condition for a finite nonzero line radius is not merely η crossing 2: it is that σ grows to cancel the logarithmic area contraction, with a finite constant left over. With γ_A=(1/2)ln(ω₀/ω), L/R=exp(σ−γ_A). If ω→0 and σ−γ_A→ln C then L→RC and S→0. If σ−γ_A→−∞, both go to zero.

## 2. Exact constant-ratio experiment (M8)

For k=k₀/(1+ηω₀t)² with constant η>0, set τ=∫ωdt=ln(1+ηω₀t)/η. In this clock the trace-free generator K=B/ω is constant and K²=h²I, h²=η²/4−1. Hence N=cosh(hτ)I+sK, where s=sinh(hτ)/h, continued to s=τ at h=0 and sin(sqrt(−h²)τ)/sqrt(−h²) for h²<0. Taking half the trace of G gives z=1+η²s²/2. Therefore

```text
σ = asinh(η |s|/2)
L/R = exp(−ητ/2 + σ)
S/R = exp(−ητ/2 − σ).
```

Three regimes: bounded, recurrent shape anisotropy (η<2); critical, polynomial shape stretching in the phase clock (η=2); exponential shape stretching (η>2). The common area factor wins in **all three**, so the limit is a point. For η>2 the long/short radii are asymptotically proportional to exp[(−η/2±h)τ], with h<η/2. This matches the Euler equation's inverse-square oscillatory/nonoscillatory threshold. The constant-ratio example does not prove that every schedule passing η=2 has a finite limiting line.

See `figures/matrix_radius.pdf` for the exact radius experiments (three panels, with different vertical scales) and a test of the naive instantaneous-spectrum prescription. This example is inverse-square **stiffness**, not an anharmonic potential.

## 3. Scale blocks connect early oscillations to late freezing (M5–M6)

The general generator matrices do not commute. Given a partition, approximate M by the *chronologically ordered* product of exp[∫A dt] on each interval. Its determinant equals ω/ω₀ exactly, and removing the area factor gives the product of det-one exp[∫B dt]. Each block needs only the phase integral ∫ωdt and the log-frequency drop ∫gdt=ln(ω(a)/ω(b)). Since the traceless 2×2 exponent squares to a scalar matrix, each block exponential can be calculated by sin/cos or sinh/cosh (with the nilpotent limit); no Bessel function is needed. Matrix multiplication preserves the phase rotation between blocks. This is a scale normalization and standard matrix product approximation, **not** a new perturbative RG derivation in the Chen–Goldenfeld–Oono sense.

Absolute error control: let F(t)=∫_a^t A(s)ds. Differentiation gives (exp F)'=∫₀¹ exp[(1−u)F] A(t) exp[uF]du. Compare with A(t)exp F. The symmetric part of A and F is negative semidefinite, so all the exact evolution and matrix exponentials here are contractions in the Euclidean operator norm. By the identity for a matrix commutator with an exponential, the norm of the derivative residual is ≤(1/2)||[A(t),F(t)]||. Variation of constants gives the local matrix error bound

```text
e_j = (1/2) ∫_a^b ∫_a^t | ω(t)g(s) − g(t)ω(s) | ds dt.
||M_approx − M|| ≤ sum_j e_j.
```

The commutator norm stated follows from A=ωJ−gP_x and ||[J,P_x]||=1. A telescoping product proves the global bound; singular values are 1-Lipschitz in operator norm. Absolute errors in radii are thus bounded by R sum e_j. A small absolute error need not imply a small relative error in a very thin radius. Use the exact product relation if L is bounded away from zero. For the final velocity coefficient vector, add the tail bound ∫_T^∞(1/ω₀+t)ω²dt, using |v|≤1 for an initial unit vector and |q(t)|≤1/ω₀+t. A small vector error controls the terminal radius and angle provided the vector's norm is well separated from zero.

In units m=ω₀=R=1, using Δ=0.25 step rule dt≈Δ/(ω+g):

| k(t) | blocks | block estimate C | independent exact C | coefficient vector error | absolute vector bound (numerically evaluated) |
|---|---:|---:|---:|---:|---:|
| exp(−0.16t) | 106 | 0.221165055 | 0.221268649 | 0.00021956 | 0.00461748 |
| (1+t/5)^−4 | 72 | 0.214024798 | 0.214064070 | 0.00009958 | 0.00341718 |

See matrix_method.py and matrix_checks.json for refinement tests. The bounds are mathematically motivated inequalities; floating quadrature evaluations are not interval-certified.

**Why not just integrate the local eigenvalue?** For ω=ω₀exp(−gt), test the prescription σ=0 until g=2ω, then integrate sqrt(g²/4−ω²). It predicts C_local=sqrt(g/(eω₀)). To see this, let u=2ω/g and integrate the deviation from g/2: ∫₀¹(sqrt(1−u²)−1)du/u=ln2−1. By contrast, the exact terminal coefficient is (−J₁(ω₀/g), J₀(ω₀/g)), giving C∼sqrt(2g/(πω₀)). Ratio C_local/C→sqrt(π/(2e))≈0.76017. So this particular naive local prescription misses about 24% even as aging becomes slow. It is not a disproof of all eigenvalue approximations or RG matching schemes. It identifies a missing connection factor.

## 4. Energy splitting and the wave analogy (E1–E2, B1–B4)

E=m(X²+v²)/2, so equal-energy starts are a circle. At time t, the largest and smallest energies across its initial phases are E_+=mL²/2 and E_−=mS²/2. Their product is E₀² k/k₀. For initial phase φ, E(t,φ)=E_+ cos²(φ−φ_+)+E_− sin²(φ−φ_+), where φ_+ is the right singular vector direction of M. These are energies of distinct starts, not a division of one particle's energy. For line class, E_+→E₀C² and E_−∼E₀(k/k₀)/C².

The complex action coordinate w=(Q+iP)/sqrt(2), Q=sqrt(mω)q, P=p/sqrt(mω), obeys

```text
w' = −iω w − (g/2) w*
b = exp(iτ)w,  b' = −(g/2) exp(2iτ) b*
w(t)=α w(0)+β w(0)*, |α|²−|β|²=1
L/r_A=|α|+|β|, S/r_A=|α|−|β|.
```

This exact conjugate-mode mixing is the useful analogy to WKB connections, wave scattering, and quantum oscillator squeezing. Fast rotation averages the conjugate term; slow rotation allows coherent mixing. This does not identify tunneling or a real/complex turning point in an arbitrary positive, monotonic k. Such k need not have analytic continuation; exponential k is entire and has no finite zeros.

An effective scalar turning point can arise after changing equations: in the phase clock v obeys v_{ττ}+η v_τ+v=0. Removing the first derivative yields Y_{ττ}+[1−η²/4−(dη/dτ)/2]Y=0. For constant g exponential, dη/dτ=η², so the coefficient crosses zero at η=2/sqrt(3), not the local matrix threshold 2. Coordinate choice matters. For inverse-fourth k the leading displacement WKB is even exact (residual 3ω'^2/(4ω^4)−ω''/(2ω³)=0), yet the energy ellipse splits because reconstruction of v includes the derivative shear.

A quantized time-dependent oscillator has d⟨H⟩/dt=k'⟨q²⟩/2 for sufficiently regular states; it actually loses expected energy when k decreases. No claim that a wave finding another path lowers a pressure follows from our scalar model. Fixed-flux WKB amplitude can grow near a simple turning point. A uniform connection formula for the shape and initial phases, checked against Long's and Leander's existing results, is a sensible future problem.

## 5. The terminal map and its limits (T1–T10, I1–I7)

For ∫₀^∞tω²dt finite, energy monotonicity bounds v and q=O(1+t), so v' is integrable. A bounded homogeneous solution h→1, h'→0 is given on a sufficiently late tail by h=1−Kh, Kh(t)=∫_t^∞(s−t)ω²(s)h(s)ds; choose D=K1(T)<1 and extend h backwards. The Wronskian h v−h' q is constant. Since th'→0, it equals v∞. The row vector c=(−h'(0)/ω₀,h(0)) is nonzero by uniqueness, and v∞=c·(X₀,v₀). Thus the terminal half-length is RC for C=||c||, and stopping is the diameter perpendicular to c, independent of R. Conversely any v∞≠0 implies q/t→v∞ and v' eventually has fixed sign. Convergence of v then implies ∫tω²dt finite. This is the sharp criterion for existence of a finite nonzero terminal velocity, already treated in Long III; it does not establish existence of a limit for every possible nonintegrable monotonic law. In the finite-first-moment class, zero terminal velocity means the solution is a multiple of h and approaches a finite q∞.

For D<1, the alternating Volterra series gives 1−D≤h(T)≤1−D+D² and I(1−D)≤h'(T)≤I, I=∫_T^∞ω²ds. Midpoint substitution into Wronskian produces absolute v∞ error ≤[D² |v(T)|+ID |q(T)|]/2. Since h>0, (q/h)'=v∞/h². For v∞≠0, a future crossing strictly after T exists iff q(T)v∞<0, and there is exactly one. Its delay obeys (1−D)²x≤delay≤x, x=−q(T)/(h(T)v∞). This is a useful testable late-time bound, not a general crossing count; no novelty claim.

Rest release has v₀=0 and v∞=−h'(0)X₀/ω₀. A constant-stiffness preparation for duration P rotates the coefficient row by the known phase ω₀P, so a stationary-release stop can always be tuned in a half-open interval of length π/ω₀. Joining the constant hold to a smooth aging schedule may require a smooth join; a piecewise C¹ nonincreasing schedule suffices. For inverse-fourth k=k₀(1+t/T)^−4, s=ω₀T, u=1+t/T, h=u sin(s/u)/s. Then c=((s cos s−sin s)/s², sin s/s); stopping from rest occurs at nonzero roots tan s=s, first s≈4.493409. This is a benchmark for more general root-solving methods, not a preferred universal law.

No nontrivial initial condition can tend to q=0 for positive nonincreasing k: differentiating q²+v²/ω² gives v² d(ω^−2)/dt≥0. If q→0 with infinitely many zeros there are rests between them; at each rest |q| is bounded away from zero. Otherwise q has a fixed sign on the tail, so (for q>0) q''<0, and approaching zero without crossing is impossible: eventually negative velocity must remain negative. The negative case is symmetric. This follows from a known envelope identity, also in Long III. A zero point in dilation need not be a zero physical position.

## 6. Model comparison and scope of the Laurent idea (L7, N1)

If k∞>0, drawn area in (X,v) does not vanish. If k tends to zero and has an asymptotic inverse-power Laurent expansion, the leading nonzero inverse power controls first-moment finiteness: n≥3 gives the finite line class. n=1 with controlled differentiated asymptotics yields a point by WKB residual integrability; the exact inverse-square law (n=2) yields a point as in section 2. At boundaries, a logarithmic modification can change the result: k/m∼c t^−2(log t)^−p satisfies the finite-first-moment condition iff p>1. Laurent expansions are examples, not a condition on all monotone stiffness functions. No exhaustive topology classification is yet given for nonintegrable irregular tails.

The comparison on page 6 normalizes ω₀=1, k(10)/k₀=e^−1. The exponentials include the stretched-exponential class considered by Strogatz and Krisner/Troy. The inverse powers illustrate the three asymptotic categories. Columns include phase budget (integral of ω), terminal half-length per initial radius C, stationary-release coefficient c_x and stopping angle modulo 180°. Phase budget is not an exact crossing count. For p<1 the derivative at release is singular but k is continuous and absolutely continuous on finite intervals, and energy loss holds almost everywhere. Calculations use independent special-function benchmarks where available; none is required by the general matrix method.

A future genuinely nonlinear experiment would use V(q,t)=k₂(t)q²/2+k₄(t)q⁴/4. Nonnegative declining coefficients preserve canonical area and give dE/dt=∂V/∂t≤0. But a fixed linear terminal map, ellipse, and energy-independent stopping diameter cannot be assumed. This is distinct from inverse-fourth time dependence of a linear spring.

## 7. Exact two-energy reconstruction and provenance (R1–R4, revision 9)

This calculation originated in our private discussion: normalize an equal-energy circle by its known collapsing area and ask which of its principal radii survives. We then checked that independently derived formulation against older literature. The following results are not asserted to be new.

Let a and b be two orthogonal unit initial phases, for example rest at positive displacement and release at the origin with positive velocity. Let E_a(t), E_b(t) be the corresponding energies, both starting at E0. With the dilated transition M, the energy quadratic form is E0 M^T M. Its eigenvalues are E_±, its trace is E_a+E_b, and its determinant is E0²(ω/ω₀)². Consequently

    E_ad = E0 ω/ω₀
    E_mean = (E_a + E_b)/2
    E_± = E_mean ± sqrt(E_mean² − E_ad²)
    r_± = sqrt(2 E_±/m)

The same E_mean is the mean over uniformly spaced initial phases in the continuum (or any orthogonal pair); no condition on the output phase angle of the two starts is needed. The arithmetic-geometric mean inequality gives E_mean ≥ E_ad. The product of the energies is known before solving either trajectory. Thus the calculation works because a two-dimensional symmetric positive matrix is spectrally determined by its trace and determinant. The short axis is best recovered as E_ad²/E_+, avoiding cancellation. This does not require adiabatic dynamics, does not fit a guessed final shape, and does not require Bessel functions. It gives exact radii once the two energy histories are supplied, not a general closed-form function of time for every k.

The classical microcanonical ensemble result of Marko Robnik and Valery G. Romanovski (2006), arXiv:nlin/0608004, already establishes the equivalent relation between the mean and variance, namely var(E)= [E_mean²−E_ad²]/2. They also develop a transition-matrix WKB treatment. The extremal energy formula follows from their work and is not new.

Furthermore Q*=E_mean/E_ad=tr(NN^T)/2 is **exactly Husimi's nonadiabaticity parameter**, as expressed in Eq. (15) of Deffner and Lutz (2008; doi:10.1103/PhysRevE.77.021128). To check the identity, write a,b for the physical displacement solutions with a(0)=0,a'(0)=1,b(0)=1,b'(0)=0. Then

    M = [[ω b/ω₀, ω a], [b'/ω₀, a']]
    Q* = [(ω²b²+b'²) + ω₀²(ω²a²+a'²)]/(2ω₀ω).

These a,b are called X,Y (respectively) in Deffner & Lutz. This is precisely the established expression. The normalized matrix N is also the fundamental transfer in instantaneous canonical action coordinates (up to a constant scale), so det N=1 is a natural canonical normalization, not an arbitrary empirical rescaling.

There is an especially close precedent: Raam Uzdin, Emanuele G. Dalla Torre, Ronnie Kosloff and Nimrod Moiseyev, "Effects of an exceptional point on the dynamics of a single particle in a time-dependent harmonic trap" (2013), doi:10.1103/PhysRevA.88.022505. Their Eqs. (5), (8)–(11) give the normalized three second-moment evolution with variables H/ω (energy/action), L/ω (kinetic minus potential balance), D/ω (phase correlation). Their sign convention μ=(dω/dt)/ω²=−η maps directly to (z,d,f) in M7, after normalizing by E0/ω₀ and taking classical ensemble averages. They explicitly establish the critical |μ|=2 spectrum, the constant-μ frequency law, the variance ellipse aspect ratio and the semiclassical damped-oscillator analogy. The constant-ratio M8 example and critical generator are therefore established physics, not our discovery in a priority sense. For variable μ the instantaneous local spectral coalescence is not itself a proof of a uniform transition or terminal line.

For the finite-first-moment family, Q*∼C²ω₀/(2ω), because E_mean→E0 C²/2. The terminal half-length can be written C²=lim 2(ω/ω₀)Q*. This makes the singular late limit of Q* the quantity that a uniform WKB/RG connection must predict. It is not sufficient to predict the signed stopping axis; Q* contains no right singular-vector angle. Full state propagation or two signed final velocity measurements recover c. With three phase energy samples at 0, π/2 and π/4 one can recover the full symmetric input energy quadratic form; in the line limit this determines the stopping diameter up to the sign of c (not the signs of the two terminal outcomes).

The page 7 figure reconstructs both radii using the two simulated energy values plus the analytic area law, and checks those against direct singular values. This is a sanity check rather than an independent laboratory measurement. Do not claim that this reproduces the full k→0 connection from k alone, or that the general line criterion is new (Long III).

### Why the generator result is geometrical

Where L>S, let α be the output major-axis angle measured from X. Differentiating the eigenvalues of MM^T gives

    d(log L)/dt = −g cos² α
    d(log S)/dt = −g sin² α.

The rotation part cancels. A single axis is spared when it stays near vertical. Integrating gives L/R=exp[−∫g cos²α dt] and S/R=exp[−∫g sin²α dt]; the isolated times when the eigenvalues coincide can be handled by continuity of the ordered singular values. This is the physical reason for the exact radius product, and gives a second interpretation of the shape factor Q*. In the line regime the long-axis compression integral converges even though the common area contraction diverges.

### Research after prior-art discovery

- Compare the Robnik–Romanovski transition-matrix WKB resummation to the Long/Leander aging-specific connections in the singular endpoint limit ω→0; it is not obvious that their finite-endpoint asymptotics remain uniform there.
- Use Uzdin et al.'s constant-η solution as an exactly solvable local block, with a commutator-controlled connection to variable η. The challenge is to derive a cheaper analytic connection and its error, not merely integrate the 3×3 system again.
- Test any proposed connection against the exact exponential and inverse-fourth terminal maps, the constant-ratio point collapse and varied monotone tails. Check the terminal norm **and** input-phase angle. The naive eigenvalue integral's missing factor is a falsifiable benchmark, not proof of novelty.
- Investigate whether the singular ω→0 form of Q* admits useful leading asymptotics from Laurent/logarithmic/smooth general schedules, while preserving distinctions between bounded stopping and zero-speed escape. Check prior literature before making a priority claim.

## 8. Fixed-time stopping line and physical endpoint (I8–I9, revision 10)

This refines the geometry of pages 4–5, still only in the finite-first-moment line class. Let h(t) be the bounded solution normalized by h(∞)=1. The Wronskian W=h v−h' q is time-independent, and equals v∞; see section 5 for the tail estimates. Thus the set of states at any given absolute release time t₀ whose terminal velocity vanishes is

    L(t₀) = {(q,v) : h(t₀)v − h'(t₀)q = 0}.

The pair h(t₀), h'(t₀) cannot vanish simultaneously by uniqueness of solutions. The line at t₀ is the span of (h(t₀),h'(t₀)). It is a set of inputs, not a static trajectory or a phase-space sink. Under full time evolution the line is transported to L(t); a later time slice of the same history generally has a different slope. If instead one resets the same relative schedule to start at a later clock time, this merely shifts the time origin.

At t₀=0, write c=(-h'(0)/ω₀,h(0)), C=|c|. A nonzero state in the kernel has q(t)=A h(t); v(t)=A h'(t). Its initial dilated state is A(ω₀h(0),h'(0)), with length |A|ω₀C. For an initial circle of radius R the two stopping inputs therefore obey

    A = ± R/(ω₀C)
    (q∞,v∞) = (A,0)
    (X∞,v∞) = (0,0).

For the full initial disk, the stopping diameter projects to the physical segment q∞∈[−R/(ω₀C),R/(ω₀C)] at v∞=0. This has zero area; it implies neither a contraction of a nonzero canonical area nor a finite-time arrival at a stationary equilibrium. Every fixed-start nonzero rest release stops in this sense if and only if h'(0)=0 (a=0). The amplitude then changes only the physical endpoint, q∞=q₀/h(0). For the inverse-fourth example at the first positive root s=4.493409… of tan s=s, h(0)=sin(s)/s=cos(s), hence q∞≈−4.6033 q₀. No such statement for arbitrary monotone stiffness follows without the line-class tail hypotheses.

A numerical check in the exponential benchmark propagates an oriented unit stopping input and compares its final physical displacement against 1/C (ω₀=1). This checks endpoint signs and normalization; it is not independent proof of the asymptotic result. The general prediction of C and the stopping angle from k(t), with useful controlled approximation and experimental error estimates, is left for research and independent review.


## 8a. A practical timing tolerance and intentional-launch control (I10)

At the tuned hold the coefficient row is (0,±C). A perturbation δP of the hold rotates it by ω₀δP. For rest releases the absolute residual velocity is C|X₀||sin(ω₀δP)|. In the first tuned inverse-fourth example, s=4.493409457909…, b=cos(s)=−0.217233628211…, q∞/q₀=1/b=−4.60333884875… . A deliberate launch leaves v∞=b v₀. At the same tuned rate and t=2000 (ω₀=1), direct propagation gives q≈−4.603261 for unit rest displacement, v≈−0.21724463 for unit launch velocity; these finite-time values differ from the limits by tail effects. See astra_checks.json. Reset the schedule for each trial, allow sufficient travel, and report a speed tolerance with T9.

## 9. A convergent correction to an exactly solvable WKB reference

**Yes, with a change of expansion parameter.** The following derivation expands in the stiffness mismatch relative to a reference. It gives a convergent sum for the signed output, including its norm C. Convergence of the usual slow-time WKB series at ω→0 and a new renormalization-group result would require separate arguments. This is the supplementary result V1–V5. Ordered Volterra iteration is classical, as illustrated by the [Peano–Baker series](https://arxiv.org/abs/1011.1775). No priority claim is intended.

Set ω₀=1 by measuring time in units of 1/ω₀ and displacement in units of velocity divided by ω₀. Write f=ω² in these units. Choose a nonincreasing reference F starting at 1. Interpolate ω^(−1/2) by positive linear pieces u and put F=u^(−4). On each piece u exp(±i∫u⁻² dt) solves the reference equation exactly because u″=0. Match q and v at every join, including the amplitude derivative. Continue with a rising affine u on the last ray, or use free motion after a cutoff. Require ∫(1+t)F dt finite.

Let G(t,s) be the reference displacement from a unit velocity impulse at s. For an initial unit vector let q[0] be its reference motion. Compute successive corrections by

    q[n+1](t) = −∫₀ᵗ G(t,s) [f(s)−F(s)] q[n](s) ds.
    B(t) = ∫₀ᵗ (1+s) |f(s)−F(s)| ds.

The exact motion satisfies the same integral equation with q inside the integral and q[0] as the free term. Reference energy decreases, giving |∂ₜG|≤1 and |G|≤t−s. Exact energy gives |q(t)|≤1+t. After retaining orders 0 through N the remainder is the integral operator applied N+1 times to the exact q. Divide each inner displacement by 1+t and use (t−s)/(1+t)≤1. Differentiate only the outermost kernel for velocity. The ordered integration simplex then gives

    ‖c − c[N]‖ ≤ B(∞)^(N+1)/(N+1)! = ε,
    |L∞ − R‖c[N]‖| ≤ R ε.

Here c[N] is the cumulative velocity row from both input columns at infinity. The bound holds for every unit input, hence for the row norm. Each finite-order velocity has a limit since its forcing and F q[n] are integrable. The first moments make B finite. When ε<‖c[N]‖ the stopping-angle error is at most arcsin(ε/‖c[N]‖). Recover the short-radius asymptotic from LS=R²ω/ω₀. For a finite cutoff T use B(T) and add ∫_T^∞ (1+t)f(t)dt for the omitted exact acceleration bound.

### One independent test

For f=exp(−0.16t), 60 cells of width 4 through T=240 gave B(T)=0.386565 and a tail bound of 3.26×10⁻¹⁴ or less. I integrated the forced coefficient equations numerically. The Bessel answer was used only for comparison. The exact C is 0.221268649191457.

| Highest order | Estimated C | Observed vector error | Truncation plus tail bound, rounded up |
|---|---|---|---|
| 0 | 0.219914607033 | 1.24×10⁻² | 0.387 |
| 2 | 0.221268359595 | 5.03×10⁻⁶ | 0.00963 |
| 4 | 0.221268649673 | 5.98×10⁻¹⁰ | 0.0000720 |
| 6 | 0.221268649191 | 5.35×10⁻¹⁴ | 0.000000256 |

The analytic bounds exclude floating-point and integration error. Agreement on this example establishes no speed advantage. B can become large as aging slows. The next useful test is to hold the target angular error fixed, vary the aging rate, and compare computational cost against direct two-column propagation and existing connection formulas. Include an off-grid tuning zero and a mixed tail. A method that predicts the radius while missing the stopping angle fails the experiment. This comparison can follow publication of the guide.
