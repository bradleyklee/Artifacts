# Referee report: Artifact 34, water in eight LEGO pieces

Commit reviewed: e917537. Reviewer: Claude (Sonnet 5.6). PySCF 2.15.1.

**Recommendation: major revision.** The numbers largely reproduce. The model's electron-domain geometry is wrong.

Requirement citations: the folder defines no R/S/TC register that I found, so findings cite REFEREE.md questions Q1–Q6.

## M1 (major; Q1, Q6): the lone pairs do not have water's symmetry

From `Water_Eight_Piece.ldr`, using O = (0,10,0) and each tile's (0,4,0) point:

| Angle | Lone pair 1 | Lone pair 2 |
| ----- | ----------- | ----------- |
| H1    | 162.05°     | 80.38°      |
| H2    | 80.38°      | 162.05°     |

C2v water needs all four equal. Also, the H–O–H bisector is 25.02° from being opposite the lone-pair bisector, and the two planes meet at 25.02° instead of 90°.

Cause: both links roll in the same sense, giving a mirror x=z that swaps the hydrogens **and** the lone pairs. In water, the mirror that swaps the hydrogens leaves each lone pair in place.

**No roll angles fix this with these four stud assignments.** C2v needs h1−h2 perpendicular to the lone-pair (xz) plane. Its x component is at least a−b = 20.16 LDU > 0, since a = 29.81 and b = 9.66.

**Partial improvement:** roll the links in opposite senses, φ = 73.80°. This keeps H–O–H = 104.5424° and aligns the bisectors exactly. The planes are then only 22° apart, and the LP–H angles are still unequal. I did not check this pose for collisions.

The saved audit checks the lone-pair/lone-pair angle (90°), never lone pair to H. Either redesign, or state plainly that the red caps do not represent domain directions.

## Minor

- **m1 (Q4).** "1657.86 cm⁻¹" is a constrained fixed-r value. A full three-coordinate harmonic analysis at the optimized geometry gives ω1 = 3838.8, **ω2 = 1641.4**, ω3 = 3942.8 cm⁻¹. Report ω2.
- **m2 (Q5).** Along the true ν2 normal mode the double-harmonic intensity is **71.3 km/mol** (fixed-r at the same geometry: 69.0).
- **m3 (Q2).** All-electron correlation was used with a basis lacking core functions on O. Changing the treatment moves r(OH) by up to 0.003 Å, more than the quoted agreement with experiment.

| Treatment                            | r / Å   | angle / ° |
| ------------------------------------ | ------- | --------- |
| all-electron, aug-cc-pVTZ (author's) | 0.95885 | 104.342   |
| all-electron, aug-cc-pCVTZ on O      | 0.96057 | 104.289   |
| frozen core, aug-cc-pVTZ             | 0.96158 | 104.180   |

- **m4 (Q3).** At the CAD geometry, aug-cc-pVQZ (all-electron) gives 1.8522 D against 1.8421 D at TZ. The 0.010 D shift is comparable to the 0.015 D gap behind "0.81% lower".
- **m5 (Q3, Q6).** The RHF vs CCSD(T) table changes basis and method together. From the author's saved HF values, about 0.04 D is basis (2.025 → 1.983) and 0.14 D is correlation (1.983 → 1.842).

## Claim by claim

| Claim                                     | Status                                                                      |
| ----------------------------------------- | --------------------------------------------------------------------------- |
| Nominal H–O–H 104.5424°, O–H 31.3387 LDU  | Confirmed from the .ldr                                                     |
| Roll formula, inverse, derivative         | Confirmed by hand derivation                                                |
| Optimized geometry is stationary          | Confirmed (my gradient < 3e-7); positive harmonic frequencies, so a minimum |
| Dipole 1.8421 D at CAD geometry           | Reproduced: 1.842071 D, own finite-field code                               |
| dr/dθ ≈ −0.00051 Å/° (RHF)                | Consistent: −0.00056 at CCSD(T)                                             |
| 72 saved poses, BVH non-intersection      | **Not reproduced** (Blender not run)                                        |
| Experimental references, NIST 62.5 km/mol | **Not checked** against primary sources                                     |

## Limits

My quantum checks are new driver code on the same PySCF integral and coupled-cluster library, so they are not an independent implementation of the electronic structure. I did not run the author's scripts. The force constants are central differences of analytic gradients (steps 0.005 Å, 0.5°).

## Smallest failing test
```
O  = (0,10,0)
h  = tile_pos + tile_rot @ (0,4,0) - O   # for H tiles and lone-pair tiles
assert angle(H1, LP1) == angle(H2, LP1)  # fails: 162.05 vs 80.38
```
