# Referee request — Artifact 34: Water in eight LEGO pieces

Please audit the mathematical, electronic-structure, and visualization claims independently.
Do not treat numerically self-consistent output as a proof that the physics is correct.
Distinguish an algorithmic prediction from a value adopted from experiment.

## Questions

**Revision 2** replaces the arbitrary excursion with a coherent harmonic two-state expectation. Please check the new physics before accepting the visual interpretation. The earlier electronic and CAD checks remain relevant.

1. **CAD geometry.** Re-derive the symmetric roll formula from the nominal LDraw joint
   geometry in README.md; check the inverse, angular derivative, and ideal limits.
   Inspect audit_cad.py: are the H and O reference points defined consistently,
   is the BVH check meaningful (and what does it not show), and do the saved
   frame angles follow the advertised temporal law? The actual .blend and LDraw
   dependencies are in Water_Bending_Source.zip (separate, full source archive).
2. **Equilibrium geometry prediction.** Review optimize_geometry.py. It starts with
   *unequal* O–H lengths 0.99 Å and 1.02 Å, angle 110°, and optimizes all three
   internal variables independently using the CCSD(T) total-energy analytic nuclear
   gradient. Check the analytic coordinate Jacobian, units, and convergence trace.
   Is the reported result consistent with experimental geometry to the stated
   precision? Are there plausible basis-set or solver effects?
3. **Dipoles.** Independently derive the finite-electric-field estimator including
   the nuclei, verify the sign and units, compare the explicit raw energies to
   the reported µ(θ) values, and scrutinize convergence: field-step, basis
   sensitivity and PCHIP holdouts. Consider the distinction between equilibrium
   and vibrationally averaged permanent moments. Are comparisons fair?
4. **Frequency.** Derive the exact COM-corrected fixed-r angular inertia and
   compare the finite-difference energy curvature with the reported constrained
   harmonic frequency. Distinguish it from a full coupled normal-mode calculation
   and from the measured anharmonic fundamental used for display timing.
5. **IR activity.** Confirm the nonzero dipole derivative and examine the
   double-harmonic intensity estimate. Check the intensity-unit convention,
   angstrom / radian conversion and rough comparison to NIST's band strength.
   Assess whether this suffices to claim a qualitative IR-active bend rather
   than a quantitative rovibrational calculation or an actual driven trajectory.
6. **Coherent amplitude and quantum beating.** Reproduce coherent_model.py from Stillinger eq. (2.14). Check Wilson G, the symmetric mode coupling, the harmonic angle matrix element, the sign and magnitude of radial displacement, and the distinction between the measured phase frequency and predicted harmonic scale. Derive the real-line density, mean, probability imbalance, and linearized dipole moment independently. Check the rendered phase, plotted mean and ranges against the CAD measurement. Assess whether the deliberately hybrid harmonic-amplitude/measured-frequency model is adequate for a scientific cartoon, not a full anharmonic wave packet.
7. **Publication.** Identify any unsupported precision, misleading labels or
   conflations. Recommend specific corrections, independent computations or
   a minimal counterexample. Distinguish major from minor concerns and provide
   direct commands / observed outputs where possible.

## Fast check

```
python -m pip install numpy scipy
python coherent_model.py
python marker_symmetry.py
python verify.py
```

## Full independent computations (several minutes with BLAS threads)

```
python -m pip install pyscf==2.15.1
python optimize_geometry.py
python correlated.py
python legacy_rhf.py
```

correlated.py resumes from existing correlated.json; move that file to a separate
name before executing if independent fresh recomputation is desired. Preserve
the archived baseline first. optimize_geometry.py overwrites its output with
a full new trace; run in a fresh copy. PySCF version recorded in output of geometry
optimizer. The archived finite-field energy data and CAD measurements are
retained separately from verification, so numerical claims can be checked
without trusting the original plotted output. The legacy RHF data are not used
in the final movie. See README.md for citations and model limitations.

A useful report would include an acceptance recommendation, a claim-by-claim
table, major limitations, and the smallest failing test if any. Claude supplied an independent driver-based review of revision 1 (commit e917537); see FromClaude/Referee.md and FromClaude/Response.md. Claude subsequently assessed revision 2 and recommended accept with minor corrections (FromClaude/Round2.md). The attribution correction is made, and Brad declined the suggested on-screen caveat. No subsequent reviewer sign-off on these final decisions or human peer review is claimed. The red caps are decorative symbols only; the updated marker_symmetry.py and CAD audit specifically reproduce the symmetry limitation under the hypothetical directional interpretation.
