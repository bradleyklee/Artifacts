# Water in eight LEGO pieces

**Artifact 34 • final visual polish • 28 December 2026.**  
**Review status:** Claude’s second-round recommendation is accept with minor corrections. The attribution correction is made; the proposed on-screen caveat was declined by Brad. The animation remains unchanged.

[MP4 animation](Water_Bending.mp4) · [Full reproducible source](Water_Bending_Source.zip) · [Referee extract](Water_Bending_Referee.zip) · [Claude's report](FromClaude/Referee.md) · [Response to Claude](FromClaude/Response.md) · [Round-two assessment](FromClaude/Round2.md) · [Coherent model](coherent_model.json) · [Numerical checks](verification.json)

![Water bending animation](Water_Bending.gif)

A gas-phase H₂O bending-mode visualization, developed with Brad Klee and ChatGPT, 28 December 2026. Final visual polish (following the documentation revision after review of revision 1): the revision-2 LEGO poses depict the oscillating mean angle of a deliberately simple coherent two-state quantum model. This is a harmonic-amplitude / measured-frequency surrogate, not an experiment, a literal nuclear trajectory, an automatically driven LEGO mechanism, or a full anharmonic rovibrational solution. The original arbitrary ±10° excursion has been replaced by a derived ±8.85° amplitude. The correlated electronic ground-state scan is retained.

## Parts and geometry

| LDraw ID | Colour | Count |
|---|---|---:|
| 4733 | Light bluish gray | 1 |
| 65578 | Light bluish gray | 2 |
| 98138 | Blue | 2 |
| 98138 | Red | 2 |
| 98138 | Light bluish gray | 1 |

**Scope:** the red caps are decorative, count-only symbols for oxygen’s two lone pairs. They represent neither physical positions of electrons nor electron-domain directions, orbital axes, orbital shapes, or quantitative red–blue angles. The 90° red-cap separation is a LEGO attachment choice, not a molecular electron-domain angle. The assembly is a scientific cartoon of the H–O–H geometry, not a four-direction electron-density model. O is **defined** as the intersection of the four lateral stud axes at (0,10,0) LDraw units in the hub's frame (not the brick body centroid). H is defined as the centre of each cylindrical blue tile halfway through its height (0,4,0) in that tile's local frame. This convention fixes the meaning of the angle; the visible outline is not the angle measurement.

With the two adjacent lateral stud directions x,z and common roll φ, the blue tile centres relative to O are
`h1=(a,-b sin φ,-b cos φ)` and `h2=(-b cos φ,-b sin φ,a)`,
where `a=6+(10.0104+23.6673)/sqrt(2)=29.8137300448` LDU and
`b=(-10.0104+23.6673)/sqrt(2)=9.6568866000` LDU.
Therefore the distance is sqrt(a²+b²) ≈31.3387 LDU for either bond, and

```
cos θ = [-2ab cos φ + b² sin² φ]/(a²+b²)
cos φ = [-a + sqrt((a²+b²)(1-cos θ))]/b
dθ/dφ = -2b(a+b cos φ) sin φ / [(a²+b²) sin θ].
```

The ideal symmetric roll range is 54.105°–125.895°, before collision or fit constraints. At the CAD design centre θ₀=104.5424°, φ=57.14248° and dθ/dφ=-0.598224 (degree/degree or rad/rad). The CAD target centre is a chosen approximation to the known experimental geometry, not a prediction from the LEGO pieces. Every saved integer pose (72) was independently measured from the evaluated Blender transforms, with a maximum angle residual 0.000015°, fixed bond lengths to 0.000006 LDU, and electron-marker angle 90° to 0.000033°. All 21 pairs of non-mating parts were checked using triangle-surface BVH intersection; none intersected at sampled poses. This does not prove continuous collision-freedom, containment absence, tolerance, clutch, or physical fit. Intended direct mates were excluded. No stand.

## Referee finding: electron markers and symmetry

Claude’s report on revision 1 (commit `e917537`) correctly identified a discrepancy
if the red caps are interpreted as electron-domain directions: at the nominal pose,
the four H-to-red angles are 162.05°, 80.38°, 80.38°, 162.05°. The relative
bisector opposition error and acute interplane angle are both 25.02°; the latter
would be 90° for the particular idealized C2v four-direction construction.
The hydrogen-swapping reflection of water does not fix these two decorative red caps.

This is a confirmed property of the LEGO geometry, not a physical feature of water.
A p orbital has a nodal plane and a spatial distribution, not a point that is a
lone-pair position. Symmetry-adapted molecular orbitals and localized orbital
representations need not assign identical geometrical directions to two lone pairs
(see reference 11). Our red caps do not depict either orbital representation.

We independently read the LDraw transforms and extended the referee’s obstruction
to all 24 direct-fit assignments of the two adjacent red caps, the two blue
65578 links and the remaining grey cap on the five studs. For the ideal roll
linkage on an axis n, h=a n+b u where u is unit and perpendicular to n.
If either hydrogen stud axis lies in the red-cap plane, the projection of
h1−h2 along that axis has magnitude at least a−b=20.157 LDU
(or 2a for opposite studs). It cannot be perpendicular to the red-cap plane,
as required to swap the hydrogens while fixing each red mark individually.
If both H stud axes are normal to that plane they must be opposite; the
smallest possible H–O–H angle is then 2 atan(a/b)=144.105°, outside our
95.69°–113.39° mean-angle range. This proof assumes the same direct-fit roll
cone, perpendicular red placements and distinct studs; it is not a claim about all
possible eight-piece assemblies. The fifth stud has the same 6 LDU port
offset in the hub CAD.

The refitted CAD audit now measures every H-to-red angle, interplane angle
and bisector error and archives the negative symmetry result. The minimum
hydrogen-swap red angle mismatch over the 72 frames is 77.62°.
We deliberately retain the eight-piece build and revision-2 motion, as their purpose is to illustrate the nuclear bending expectation. After the referee response, a cosmetic revision changed only the shading and left/right label colors in the angular density plot.
The 90° cap spacing is decorative and the blue-cap geometry, dipole model,
frequency and coherent density remain the quantitative content.
See [the referee report](FromClaude/Referee.md) and [our response](FromClaude/Response.md).
The first referee report predates revision 2. In the subsequent [round-two assessment](FromClaude/Round2.md), Claude recommends accept with minor corrections and reports an independently calculated bend amplitude of 8.859° versus our 8.851°, confirms the probability formulas and saved CAD angle law, and notes that Blender and the primary constant sources were not independently checked. The attribution error identified in round two is corrected here; the suggested on-screen caveat was declined by Brad in favor of the existing written scope statement. The animation is unchanged after the color refinement.

## Independent equilibrium geometry prediction

The quantum optimization was initialized at *unequal* r₁=0.99 Å and r₂=1.02 Å with angle 110°, rather than any measured equilibrium geometry. All three internal coordinates were free; no equality constraint or experimental geometry target was used. Using all-electron CCSD(T)/aug-cc-pVTZ, analytic Cartesian nuclear gradients and an exact internal-coordinate Jacobian, BFGS converged after nine energy/gradient evaluations to:

| Quantity | Predicted | Spectroscopy reference (Karton & Martin, Table VII) |
|---|---:|---:|
| O–H 1 | 0.95885093 Å | 0.9572–0.9584 Å (two reported equilibrium analyses) |
| O–H 2 | 0.95885058 Å | same |
| H–O–H | 104.34248° | 104.44–104.52° (two reported equilibrium analyses) |
| Energy | −76.3575310295 Eh | not compared |
| Max internal gradient | 5.88e−7 Eh/Bohr or Eh/rad | optimizer target <2e−6 |

Compared to the two spectroscopy analyses, the angular deviation is approximately 0.10–0.18°, and the bond length deviation is 0.00045–0.00165 Å for this specific treatment only. These are differences, not uncertainty estimates. Claude independently confirmed a stationary minimum with positive harmonic frequencies (same PySCF implementation, new driver). The reviewer also reported sensitivity to the treatment of core correlation:

| Treatment (referee-reported comparison) | r(OH) / Å | angle / ° |
|---|---:|---:|
| All-electron aug-cc-pVTZ | 0.95885 | 104.342 |
| All-electron aug-cc-pCVTZ on O | 0.96057 | 104.289 |
| Frozen-core aug-cc-pVTZ | 0.96158 | 104.180 |

The bond-length shifts are comparable to or larger than the original discrepancies with spectroscopy. No basis-limit extrapolation or independent electronic-structure implementation was performed. The referee results use new driver code on the same PySCF integral and coupled-cluster library; their raw driver and trace are not in our packet. The CCSD(T) gradient solver emitted Krylov residual warnings at approximately 1e−8 (requested 1e−9); the final internal gradients are much smaller than the BFGS threshold but the warnings are retained in geometry_run.log. The fast verifier checks the internal-coordinate Jacobian against finite differences of coordinates and replays the internal gradient from saved Cartesian gradients.

The movie intentionally retains the chosen CAD centre 104.5424° and r=0.957848 Å for the dipole scan; the independent optimized geometry is reported here, **not passed off as the animation's imposed geometry**. The CAD centre differs by 0.20° from the correlated minimum. The calculation is already within a small fraction of the 17.70° peak-to-peak visual excursion, and the chosen nominal angle is close to the spectroscopic geometry. This makes the model quantitatively useful as an illustration without implying exact equilibrium prediction.

## Timing and physical model — revision 2

For the gas-phase bending fundamental ν₂ = 1594.7 cm⁻¹, f=cν̃=47.80790 THz and T=20.917 fs. These values are adopted from spectroscopy, not a prediction of the animation. Our reference CAD centre 104.5424° and fixed O–H distance 0.957848 Å are the equilibrium parameters of the 1994 spectroscopically refined PES (reference 9). In a harmonic approximation the diagonal angle expectations are equal to this centre. An exact anharmonic midpoint could differ.

### Derive the angle amplitude instead of choosing it

Starting from Stillinger (1975), eqs. (2.13–2.15), with the quoted force-constant units 10⁵ dyn/cm = 100 N/m, let s=(Δr₁+Δr₂)/√2 and q=rₑΔθ (metres; angle in radians). Use rₑ=0.9576 Å and θₑ=104.5° for this published harmonic force model only; the CAD retains the more recent spectroscopic reference geometry above. The symmetric stretch/bend potential is ½(s,q) F (s,q)ᵀ, with F in N/m:

```
F = 100 [[8.454 - 0.101, sqrt(2)*0.228],
         [sqrt(2)*0.228, 0.761]]
G = [[1/mH+(1+cos θₑ)/mO, -sqrt(2)*sin θₑ/mO],
     [-sqrt(2)*sin θₑ/mO, 2/mH+2*(1-cos θₑ)/mO]]
```

G is the Wilson inverse-mass matrix (B M⁻¹ Bᵀ, independently checked with Cartesian gradients). Set S=G^(1/2), diagonalize S F S = L diag(ω²) Lᵀ, and transform the harmonic ground-to-one-quantum coordinate matrix elements via S L diag(sqrt(ℏ/(2ω))). Isotope masses are H-1 and O-16. This yields:

| Quantity | Value |
|---|---:|
| Harmonic bend frequency (calculated) | 1649.21 cm⁻¹ |
| Harmonic symmetric stretch frequency (calculated) | 3831.86 cm⁻¹ |
| Bend angular transition matrix element A | 8.85091° |
| Symmetric-stretch contribution to angular zero-point RMS | 0.01417° |
| Each O–H bend transition displacement magnitude | 0.004005 Å |
| Bend angular RMS in vibrational ground state (both symmetric modes) | 8.85092° |
| Published ground-state angular RMS, for comparison (Stillinger Eq. 2.15) | 8.72° |

The 3.4% difference between the calculated harmonic bend frequency and the measured fundamental is consistent with the importance of anharmonicity. Do not interpret that discrepancy as a statistical confidence interval. The fixed-r simplification drops an estimated ≈0.004 Å symmetric bond-length excursion (≈0.42% of the nominal bond length); the small symmetric-stretch angular zero-point contribution is also omitted from the displayed one-coordinate density.

### Coherent state and probability transfer

Let |0⟩, |1⟩ denote the ground and first excited bend harmonic wavefunctions (other modes in the ground state). The illustrative state is a pure, equal, coherent superposition, not an incoherent mixture:

```
ψ(t) = (ψ₀ + exp(-iχ(t)) ψ₁)/sqrt(2)
y = (θ-θ₀)/A
ψ₀(y) = (2π)^(-1/4) exp(-y²/4)
ψ₁(y) = y ψ₀(y)
p(y,t) = exp(-y²/2)/sqrt(2π) * (1+y²+2y cos χ(t))/2
<θ> = θ₀ + A cos χ
P_right - P_left = sqrt(2/π) cos χ
```

This follows from orthonormal harmonic eigenfunctions, ⟨0|y|1⟩=1 and direct integrals over y. The equal coherent preparation maximizes the expectation amplitude among normalized pure superpositions of the two chosen states. The first excited stationary state alone does not oscillate. Distribution peaks need not coincide with the mean; the LEGO assembly traces the mean, not an individual molecule. The chart shows density per dimensionless coordinate y with horizontal axis converted to degrees (density per degree is p/A); the red fill is one continuous nuclear angular probability density, not electron density. The left/right percentages are integrated probabilities on the full harmonic real line, split at the nominal angle. Color is a stylistic choice, not an electron label. Quantum tails extend beyond the displayed range. No hard molecular maximum/minimum angles are claimed: 95.69°–113.39° are extrema of this particular expectation-value model only.

For display time t, choose χ=π/2+2πt/3s so that the video begins at the mean and initially closes. The MP4 is 6 s (two cycles; 144 frames at 24 fps, 36 time samples per cycle, each duplicated); GIF one cycle. The physical period is 20.917 fs, so display is ≈1.4342e14 times slower. The phase uses the measured vibrational gap while the amplitude and density use harmonic wavefunctions; this intentionally mixes experimental timing and harmonic shape, not an exact solution of a single anharmonic Hamiltonian. A prepared, oriented molecule with perfect coherence is assumed; no field strength, rotational ensemble, dephasing or preparation efficiency is modeled.

### Dipole in the same model

Linearize the existing correlated fixed-r dipole surface about θ₀: μ(θ)≈μ₀ + k(θ-θ₀), k=-0.01464979 D/degree, μ₀=1.842071 D. Then ⟨μ⟩=μ₀+k A cos χ, using the same probability density. The approximate signed transition moment is kA=-0.129664 D. Mean dipole magnitude ranges from 1.7124 to 1.9717 D, opposite in phase to the angle. This is a linearized, body-fixed expectation, not an exact vibrationally averaged permanent dipole, full normal-mode transition moment, or lab-frame alignment prediction. The dipole arrow points from O toward the H pair.

The source script coherent_model.py verifies the matrix construction and directly integrates normalized wavefunctions across 73 phases, checking normalization, mean angle, mean linearized dipole, and probability imbalance. The archived coherent_model.json records input-derived quantities and quadrature residuals. The 72 actual CAD geometries are independently audited against the revised temporal law; maximum residual 1.42e-5°; zero sampled non-mating surface intersections.

## Quantum calculation

At each fixed equal bond length r=0.957848 Å, the water geometry is O=(0,0,0), H=(±r sin(θ/2),0,r cos(θ/2)). Dipole is positive along +z from O toward the H pair. The physical dipole is −∂E/∂F, where the electronic Hamiltonian perturbation is +F sum_i z_i and the nuclear term −F sum_A Z_A z_A is included. All-electron restricted CCSD(T)/aug-cc-pVTZ finite-field total energies (SCF convergence 1e-12 Eh, CC convergence 1e-11 Eh) are computed at ±0.0002 a.u. for eleven geometries and repeated at half the field at the central angle. Five aug-cc-pVDZ points test basis sensitivity. Dipoles use a.u. to Debye factor 2.541746473. PCHIP monotone interpolation was used in the revision-1 overlay; coarse five-node interpolation cross-validated at six intermediate nodes to 0.000019 D (within the sampled model only). Halving the field at θ₀ changed the dipole by 0.000000152 D. The largest DZ–TZ difference at the five shared nodes is about 0.010 D; this is not a rigorous complete-basis error bound.

| Angle | Original RHF/cc-pVTZ | CCSD(T)/aug-cc-pVTZ |
|---|---:|---:|
| 94.5424° | 2.1770 D | 1.9803 D |
| 104.5424° | 2.0251 D | 1.8421 D |
| 114.5424° | 1.8561 D | 1.6862 D |

At nominal geometry the original RHF entry is 2.0251 D and the correlated TZ entry is 1.8421 D, versus the semiempirical equilibrium estimate 1.85704 D (ground-vibrational-state measured value 1.85498 D is distinct). These RHF and correlated entries change both method and basis: the authors’ own archived `correlated.json` (nominal aug-cc-pVTZ, `hf_mu_debye`) gives 1.982574 D, so the basis shift is ~−0.042 D and the correlation shift ~−0.141 D. Claude also reports an all-electron aug-cc-pVQZ dipole 1.8522 D at the CAD geometry (shift +0.0101 D versus TZ). This basis sensitivity precludes inferring sub-percent predictive accuracy from agreement at a single basis. The existing animation consistently uses the TZ scan and linearized derivative; the QZ reference point alone does not provide a QZ slope. The dipole slope at fixed r is −0.014650 D/degree (1° central difference); with 2° step it is −0.014652 D/degree. This is not a full normal-mode derivative: a real ν₂ eigenvector has some symmetric bond length change. The original RHF Hessian, at the chosen rather than method-optimized geometry, gave dr/dθ≈−0.000510 Å/° for each bond; Claude reports −0.00056 Å/° at CCSD(T), consistent with a small stretching component; neither value is a replacement for a complete anharmonic nuclear calculation. The free molecule's O also moves to keep the centre of mass fixed; the animation fixes O and the bisector for ease of viewing.

The mean of the ±F total energies estimates zero-field energy to O(F²); central angle differences give a curvature of 0.159702 Eh/rad² at θ₀ (1°), 0.159696 (2°). Fixed-r effective inertia is
`Iθ = mH r²/2 [1 − 2mH/(mO+2mH) sin²(θ/2)]`.
Using isotope masses 1.007825 u and 15.994915 u, this is 0.429959 u Å². Thus the constrained harmonic wavenumber sqrt(curvature/Iθ)/(2πc) ≈1657.86 cm⁻¹, versus experimental harmonic 1647.8–1649 cm⁻¹ and fundamental 1594.7 cm⁻¹. The former comparison is meaningful at the harmonic level; the latter differs by anharmonicity and mode coupling. The original RHF Hessian had 1808.95 cm⁻¹. Claude reports a full three-internal-coordinate CCSD(T) harmonic Hessian at the optimized geometry with frequencies 3838.8, **1641.4** and 3942.8 cm⁻¹, obtained by central differences of analytic gradients (0.005 Å, 0.5°). These are reviewer calculations, not recomputed here. The 1641.4 cm⁻¹ bend is distinct from the constrained 1657.86 cm⁻¹ result, from the published-force-constant 1649.21 cm⁻¹ prediction, and from the measured 1594.7 cm⁻¹ timing target. The lowest-order intensity estimate using the fixed-r derivative and inertia is 69.24 km/mol against NIST CCCBDB 62.5 km/mol; this is an approximate band-strength comparison, not a full anharmonic intensity prediction. Claude reports 71.3 km/mol along the full ν₂ mode and 69.0 km/mol for the fixed-r estimate at the same optimized geometry. The reviewer did not verify the experimental NIST value against primary sources. A linear fixed-r harmonic transition dipole estimate is 0.132 D. Revision 1 displayed the electronic dipole at a prescribed geometry; revision 2 uses its linearization to approximate the coherent mean dipole. The 0.132 D fixed-r measured-frequency estimate is retained as a separate cross-check, not the revision-2 amplitude.

## Files and reproduction

- Water_Eight_Piece.ldr: nominal static assembly (LDraw geometry supplied under the original CA licenses in ldraw/).
- Water_Bending_Capped.blend: original floating model used as rebuild input. Water_Bending_Rebuilt.blend: revised coherent-motion model with all 72 keyframes.
- audit_cad.py, cad_audit.json: rerun / saved measured pose audit.
- correlated.py, correlated.json: independent correlated finite-field calculation and raw signed field energies.
- legacy_rhf.py, legacy_rhf.json: earlier RHF baseline; recomputation writes a separate file.
- optimize_geometry.py, optimized_geometry.json: independent electronic energy minimization and trace.
- coherent_model.py, coherent_model.json: normal-mode derivation, coherent density and integrated expectation / dipole checks.
- verify.py, verification.json: fast numerical replay (NumPy, SciPy).
- rebuild_motion.py: regenerate the kinematics from the roll formula in a new Blend file.
- geometry_run.log, finite_field_run.log: run logs, including solver warnings.
- REFEREE.md: review questions and reproduction instructions.
- FromClaude/Referee.md, FromClaude/Response.md, FromClaude/Round2.md: the provided referee report, author response, and second-round assessment.
- marker_symmetry.py, marker_symmetry.json: separate LDraw measure and direct-fit port-assignment obstruction.
- compose.py, render_frames.py: renderer, using Blender 4.3.2, Pillow, NumPy, SciPy, FFmpeg, DejaVu Sans fonts.

Run from this directory:
```sh
python -m pip install numpy scipy pillow pyscf==2.15.1
python coherent_model.py
python marker_symmetry.py
python verify.py
# slower independent reproduction:
python correlated.py
python optimize_geometry.py
blender -b Water_Bending_Capped.blend -t 4 -P rebuild_motion.py
blender -b Water_Bending_Rebuilt.blend -t 4 -P audit_cad.py
# remove cached renders before regeneration if present:
rm -rf frames smooth composited panels sequence
blender -b Water_Bending_Rebuilt.blend -t 6 -P render_frames.py
python compose.py
```

The quantum code uses no proprietary chemical parameter fitted to the experimental dipole. Verify.py tests internal numerical consistency and does not itself recompute electronic wave functions; the full source supports independent recomputation.

## References

1. Karton and Martin, J. Chem. Phys. 133, 144102 (2010), Table VII, geometry and harmonic/fundamental values: https://api.research-repository.uwa.edu.au/ws/portalfiles/portal/9219610/1.3489113.pdf
2. Shostak et al., spectroscopic moment and vibrational corrections (1991): https://hero.epa.gov/reference/6678722/
3. IAPWS G5-01(2020), §3.4: https://mail.iapws.org/relguide/fundam.pdf
4. Lodi et al., high-level ab initio dipole comparison, J. Chem. Phys. 128, 044304 (2008): https://doi.org/10.1063/1.2817606
5. NIST CCCBDB, H2O experimental frequency/intensity: https://cccbdb.nist.gov/exp2x.asp?casno=7732185&charge=0
6. IR intensity conversion: https://pmc.ncbi.nlm.nih.gov/articles/PMC5074290/
7. PySCF: https://pyscf.org/
8. Stillinger, *Theory and Molecular Models for Water*, Advances in Chemical Physics 31 (1975), eqs. (2.13–2.15): https://fhstillinger.github.io/FrankStillingerWebsite/fhspapers/fhspaper79.pdf#page=10
9. *A Refined Potential Energy Surface for the Electronic Ground State of the Water Molecule*, J. Mol. Spectrosc. (1994): https://doi.org/10.1006/jmsp.1994.1277
10. Aieta et al., J. Chem. Phys. 153, 214117 (2020), Fig. 3, comparison of anharmonic angular distributions: https://doi.org/10.1063/5.0031391 . This motivates future refinement; its angular peak positions are not used as motion bounds.
11. *An examination of the nature of localized molecular orbitals and their value in understanding various phenomena that occur in organic chemistry*, J. Mol. Model. (2018), water example: https://doi.org/10.1007/s00894-018-3880-8
