# Water in eight LEGO pieces

**Artifact 34 • 28 December 2026 • provisional, awaiting independent review.**

[MP4 animation](Water_Bending.mp4) · [Full reproducible source](Water_Bending_Source.zip) · [Claude referee extract](Water_Bending_Referee.zip) · [Review questions](REFEREE.md) · [Numerical checks](verification.json)

![Water bending animation](Water_Bending.gif)

A gas-phase H₂O bending-mode visualization, developed with Brad Klee and ChatGPT, 28 December 2026. The animation is a classical illustrative trajectory, not an experiment, an automatically driven LEGO mechanism, or an exact quantum nuclear wave packet. The electronic ground state is recomputed at multiple geometries.

## Parts and geometry

| LDraw ID | Colour | Count |
|---|---|---:|
| 4733 | Light bluish gray | 1 |
| 65578 | Light bluish gray | 2 |
| 98138 | Blue | 2 |
| 98138 | Red | 2 |
| 98138 | Light bluish gray | 1 |

The red caps represent electron domains symbolically, not positions of electrons. O is **defined** as the intersection of the four lateral stud axes at (0,10,0) LDraw units in the hub's frame (not the brick body centroid). H is defined as the centre of each cylindrical blue tile halfway through its height (0,4,0) in that tile's local frame. This convention fixes the meaning of the angle; the visible outline is not the angle measurement.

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

The ideal symmetric roll range is 54.105°–125.895°, before collision or fit constraints. At the CAD design centre θ₀=104.5424°, φ=57.14248° and dθ/dφ=-0.598224 (degree/degree or rad/rad). The CAD target centre is a chosen approximation to the known experimental geometry, not a prediction from the LEGO pieces. Every saved integer pose (72) was independently measured from the evaluated Blender transforms, with a maximum angle residual 0.000016°, fixed bond lengths to 0.000008 LDU, and electron-marker angle 90° to 0.000040°. All 21 pairs of non-mating parts were checked using triangle-surface BVH intersection; none intersected at sampled poses. This does not prove continuous collision-freedom, containment absence, tolerance, clutch, or physical fit. Intended direct mates were excluded. No stand.

## Independent equilibrium geometry prediction

The quantum optimization was initialized at *unequal* r₁=0.99 Å and r₂=1.02 Å with angle 110°, rather than any measured equilibrium geometry. All three internal coordinates were free; no equality constraint or experimental geometry target was used. Using all-electron CCSD(T)/aug-cc-pVTZ, analytic Cartesian nuclear gradients and an exact internal-coordinate Jacobian, BFGS converged after nine energy/gradient evaluations to:

| Quantity | Predicted | Spectroscopy reference (Karton & Martin, Table VII) |
|---|---:|---:|
| O–H 1 | 0.95885093 Å | 0.9572–0.9584 Å (two reported equilibrium analyses) |
| O–H 2 | 0.95885058 Å | same |
| H–O–H | 104.34248° | 104.44–104.52° (two reported equilibrium analyses) |
| Energy | −76.3575310295 Eh | not compared |
| Max internal gradient | 5.88e−7 Eh/Bohr or Eh/rad | optimizer target <2e−6 |

Compared to the two spectroscopy analyses, the angular deviation is approximately 0.10–0.18°, and the bond length deviation is 0.00045–0.00165 Å. These are method/basis-limited predictions, not a certified uncertainty interval. The final geometry is a converged stationary point from the given start; no full correlated Hessian classification, basis-limit extrapolation, or independent electronic-structure implementation has been run. The CCSD(T) gradient solver emitted Krylov residual warnings at approximately 1e−8 (requested 1e−9); the final internal gradients are much smaller than the BFGS threshold but the warnings are retained in geometry_run.log. The fast verifier checks the internal-coordinate Jacobian against finite differences of coordinates and replays the internal gradient from saved Cartesian gradients.

The movie intentionally retains the chosen CAD centre 104.5424° and r=0.957848 Å for the dipole scan; the independent optimized geometry is reported here, **not passed off as the animation's imposed geometry**. The CAD centre differs by 0.20° from the correlated minimum. The calculation is already within a small fraction of the 20° visual excursion, and the chosen nominal angle is close to the spectroscopic geometry. This makes the model quantitatively useful as an illustration without implying exact equilibrium prediction.

## Timing and physical model

Gas-phase fundamental ν₂ ≈1594.7 cm⁻¹ (reported as 1595 cm⁻¹ on screen), hence f=cν̃=47.8079 THz and period 20.917 fs. A three-second display cycle is ~1.4342e14 times slower. The MP4 is six seconds (two cycles; 144 frames at 24 fps, 36 distinct *time samples* per cycle, each duplicated in the MP4; distinct geometric poses repeat on the return path). The GIF is one cycle. The phase law is θ(t)=104.5424°−10° sin(2πt/3s) for display t. Actual CAD keyframes and labels are aligned to this law. This frequency is adopted from spectroscopy, not extracted from the animation. The ±10° amplitude is chosen for visibility and does not represent a specified photon-driven molecular state. With fixed-r, COM-corrected inertia, a harmonic estimate of ground-state angular RMS is 8.98°, an order-of-magnitude check rather than a classical amplitude measurement.

## Quantum calculation

At each fixed equal bond length r=0.957848 Å, the water geometry is O=(0,0,0), H=(±r sin(θ/2),0,r cos(θ/2)). Dipole is positive along +z from O toward the H pair. The physical dipole is −∂E/∂F, where the electronic Hamiltonian perturbation is +F sum_i z_i and the nuclear term −F sum_A Z_A z_A is included. All-electron restricted CCSD(T)/aug-cc-pVTZ finite-field total energies (SCF convergence 1e-12 Eh, CC convergence 1e-11 Eh) are computed at ±0.0002 a.u. for eleven geometries and repeated at half the field at the central angle. Five aug-cc-pVDZ points test basis sensitivity. Dipoles use a.u. to Debye factor 2.541746473. PCHIP monotone interpolation is used in the overlay; coarse five-node interpolation cross-validated at six intermediate nodes to 0.000019 D (within the sampled model only). Halving the field at θ₀ changed the dipole by 0.000000152 D. The largest DZ–TZ difference at the five shared nodes is about 0.010 D; this is not a rigorous complete-basis error bound.

| Angle | Original RHF/cc-pVTZ | CCSD(T)/aug-cc-pVTZ |
|---|---:|---:|
| 94.5424° | 2.1770 D | 1.9803 D |
| 104.5424° | 2.0251 D | 1.8421 D |
| 114.5424° | 1.8561 D | 1.6862 D |

The original RHF dipole overestimated the semiempirical spectroscopic equilibrium estimate 1.85704 D by 9.05%; the correlated result is 0.81% lower than that estimate (ground-vibrational-state measured value is 1.85498 D, a distinct quantity). The dipole slope at fixed r is −0.014650 D/degree (1° central difference); with 2° step it is −0.014652 D/degree. This is not a full normal-mode derivative: a real ν₂ eigenvector has some symmetric bond length change. The original RHF Hessian, at the chosen rather than method-optimized geometry, gave dr/dθ≈−0.000510 Å/° for each bond; this is evidence of small coupling, not a high-accuracy value. The free molecule's O also moves to keep the centre of mass fixed; the animation fixes O and the bisector for ease of viewing.

The mean of the ±F total energies estimates zero-field energy to O(F²); central angle differences give a curvature of 0.159702 Eh/rad² at θ₀ (1°), 0.159696 (2°). Fixed-r effective inertia is
`Iθ = mH r²/2 [1 − 2mH/(mO+2mH) sin²(θ/2)]`.
Using isotope masses 1.007825 u and 15.994915 u, this is 0.429959 u Å². Thus the constrained harmonic wavenumber sqrt(curvature/Iθ)/(2πc) ≈1657.86 cm⁻¹, versus experimental harmonic 1647.8–1649 cm⁻¹ and fundamental 1594.7 cm⁻¹. The former comparison is meaningful at the harmonic level; the latter differs by anharmonicity and mode coupling. The original RHF Hessian had 1808.95 cm⁻¹. The lowest-order intensity estimate using the fixed-r derivative and inertia is 69.24 km/mol against NIST CCCBDB 62.5 km/mol; this is a useful independent order-of-magnitude/10.8% check, not a full anharmonic intensity prediction. A linear fixed-r harmonic transition dipole estimate is 0.132 D. The video displays a permanent dipole at prescribed instantaneous geometries, not the quantum transition dipole.

## Files and reproduction

- Water_Eight_Piece.ldr: nominal static assembly (LDraw geometry supplied under the original CA licenses in ldraw/).
- Water_Bending_Capped.blend: original floating model with rigid fifth-stud cap and all 72 keyframes.
- audit_cad.py, cad_audit.json: rerun / saved measured pose audit.
- correlated.py, correlated.json: independent correlated finite-field calculation and raw signed field energies.
- legacy_rhf.py, legacy_rhf.json: earlier RHF baseline; recomputation writes a separate file.
- optimize_geometry.py, optimized_geometry.json: independent electronic energy minimization and trace.
- verify.py, verification.json: fast numerical replay (NumPy, SciPy).
- rebuild_motion.py: regenerate the kinematics from the roll formula in a new Blend file.
- geometry_run.log, finite_field_run.log: run logs, including solver warnings.
- REFEREE.md: independent review questions and reproduction instructions.
- compose.py, render_frames.py: renderer, using Blender 4.3.2, Pillow, NumPy, SciPy, FFmpeg, DejaVu Sans fonts.

Run from this directory:
```sh
python -m pip install numpy scipy pillow pyscf==2.15.1
python verify.py
# slower independent reproduction:
python correlated.py
python optimize_geometry.py
blender -b Water_Bending_Capped.blend -t 4 -P audit_cad.py
blender -b Water_Bending_Capped.blend -t 6 -P render_frames.py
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
