"""Replay numerical checks from stored finite-field and CAD data; no PySCF/Blender required."""
import json, math
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.constants import c,hbar,physical_constants
P=Path(__file__).resolve().parent
from coherent_model import result as coherent
from marker_symmetry import result as markers
archived=json.loads((P/"coherent_model.json").read_text())
assert abs(archived["amplitude_deg"]-coherent["amplitude_deg"])<1e-10
assert abs(archived["linearized_dipole_amplitude_D"]-coherent["linearized_dipole_amplitude_D"])<1e-10
theta0=coherent["theta0_deg"]
A=coherent["amplitude_deg"]
d=json.loads((P/'cad_audit.json').read_text())
assert len(d['rows'])==72
assert d['max_angle_error_deg']<2e-5
assert d['max_joint_alignment_error_ldu']<1e-4
assert d['electron_angle_max_error_deg']<5e-5
assert np.ptp(d['OH_range_ldu'])<1e-4
assert not d['nonmating_surface_intersections']
# Acknowledge the negative symmetry test, do not pretend it passes.
# The symbol-only interpretation is a scope decision, not a correction to the geometry.
reported=d['marker_geometry']['nominal_pose']
nominal=markers['nominal_static_LDraw']
for key,val in reported.items():
 assert np.max(np.abs(np.asarray(val)-np.asarray(nominal[key])))<1e-4
assert d['marker_geometry']['min_H_swap_angle_mismatch_deg']>77
assert markers['candidate_assignments']==24
assert markers['opposing_port_min_HOH_deg']>theta0+A
# Analytic symmetric-roll family from LDraw transform.
T=np.array([-10.0104,19.6673,0.])+np.array([0,4.,0])
a=6+T@np.array([-1,1,0])/np.sqrt(2)
b=T@np.array([1,1,0])/np.sqrt(2)
def theta(phi):
 return np.arccos((-2*a*b*np.cos(phi)+b*b*np.sin(phi)**2)/(a*a+b*b))
def phi(th):
 return np.arccos((-a+np.sqrt((a*a+b*b)*(1-np.cos(th))))/b)
ph=phi(np.deg2rad(theta0))
deriv=-2*b*(a+b*np.cos(ph))*np.sin(ph)/((a*a+b*b)*np.sin(theta(ph)))
h=1e-5
assert abs(deriv-(theta(ph+h)-theta(ph-h))/(2*h))<1e-9
theta_range=np.rad2deg([theta(np.pi),theta(0)])
assert theta_range[0]<theta0-A and theta_range[1]>theta0+A
# Verify actual displayed sequence of 36 unique time samples.
f=list(range(19,56,2));seq=f+f[-2:0:-1];i=seq.index(37);seq=seq[i:]+seq[:i]
assert len(seq)==36
target=theta0-A*np.sin(2*np.pi*np.arange(36)/36)
assert np.max(np.abs(target-np.array([d['rows'][i-1]['theta'] for i in seq])))<2e-5
# Finite-field electronic-energy derivative (includes nuclear term).
rows=json.loads((P/'correlated.json').read_text())
for row in rows:
 assert abs(row['mu_debye']-(row['energy_minus']-row['energy_plus'])/(2*row['field'])*2.541746473)<1e-10
tz={round(q['theta']-theta0,6):q for q in rows if q['basis']=='aug-cc-pvtz' and q['field']==.0002}
dz={round(q['theta']-theta0,6):q for q in rows if q['basis']=='aug-cc-pvdz' and q['field']==.0002}
half=next(q for q in rows if q['basis']=='aug-cc-pvtz' and q['field']==.0001)
mu=lambda x:tz[x]['mu_debye']
E=lambda x:(tz[x]['energy_plus']+tz[x]['energy_minus'])/2
x=sorted(tz)
assert x==[-10,-7.5,-5,-2,-1,0,1,2,5,7.5,10]
assert np.all(np.diff([mu(i) for i in x])<0)
field_diff=half['mu_debye']-mu(0)
assert abs(field_diff)<1e-4
coarse=PchipInterpolator([-10,-5,0,5,10],[mu(i) for i in [-10,-5,0,5,10]])
holdouts=[-7.5,-2,-1,1,2,7.5]
interp_error=max(abs(float(coarse(i))-mu(i)) for i in holdouts)
assert interp_error<.001
# Approximate constrained-angle harmonic frequency using COM-corrected inertia.
r=.957848
mH=1.007825;mO=15.994915
I=mH*r*r/2*(1-2*mH/(mO+2*mH)*math.sin(math.radians(theta0/2))**2)
I_si=I*physical_constants['atomic mass constant'][0]*1e-20
derivatives={}
for h in (1,2,5,10):
 dmu=(mu(h)-mu(-h))/(2*h)
 curvature=(E(h)-2*E(0)+E(-h))/(math.radians(h)**2)
 nu=math.sqrt(curvature*physical_constants['Hartree energy'][0]/I_si)/(2*math.pi*c*100)
 intensity=42.2561*(dmu*180/math.pi/math.sqrt(I))**2
 derivatives[str(h)]={'dipole_D_per_deg':dmu,'curvature_Eh_per_rad2':curvature,'constrained_harmonic_cm-1':nu,'double_harmonic_intensity_km_per_mol':intensity}
assert abs(derivatives['1']['dipole_D_per_deg']-derivatives['2']['dipole_D_per_deg'])<1e-5
assert abs(derivatives['1']['constrained_harmonic_cm-1']-derivatives['2']['constrained_harmonic_cm-1'])<1
assert abs(mu(0)-1.85704)<.03
# Independent optimization trace checks: exact internal Jacobian verified by FD.
opt=json.loads((P/'optimized_geometry.json').read_text())
assert opt['converged'],opt.get('status')
hist=opt['history']
assert len(hist)>=3
assert np.max(np.abs(np.asarray(hist[0]['r_angstrom'])-[.99,1.02]))<1e-9
assert abs(hist[0]['theta_deg']-110)<1e-9
def geom(x):
 a,b,t=x
 return np.array([[0,0,0],[a*np.sin(t/2),0,a*np.cos(t/2)],[-b*np.sin(t/2),0,b*np.cos(t/2)]])
for row in hist:
 x=np.array(row['x']);eps=1e-5
 jac=np.stack([(geom(x+eps*e)-geom(x-eps*e))/(2*eps) for e in np.eye(3)],axis=-1)
 g=np.einsum('ij,ijk->k',np.array(row['cartesian_gradient_Eh_per_bohr']),jac)
 assert np.max(np.abs(g-row['gradient_internal']))<1e-9
assert np.max(np.abs(hist[-1]['gradient_internal']))<2e-6
assert opt['energy_Eh']<hist[0]['energy_Eh']
assert max(abs(np.array(opt['r_angstrom'])-.958))<.003
assert abs(opt['r_angstrom'][0]-opt['r_angstrom'][1])<1e-5
assert abs(opt['theta_deg']-104.5)<.3
f_phys=1594.7*100*c
sigma=math.sqrt(hbar/(2*I_si*2*math.pi*f_phys))
result=dict(marker_geometry=d["marker_geometry"],marker_port_assignment_obstruction=markers,coherent_model=coherent,theta_range_deg=theta_range.tolist(),roll_at_nominal_deg=float(np.rad2deg(ph)),dtheta_droll=float(deriv),display_period_s=3.,physical_period_fs=1e15/f_phys,slowdown_ratio=3*f_phys,nominal_dipole_D=mu(0),electronic_scan_dipole_range_D=[mu(10),mu(-10)],field_step_delta_D=field_diff,coarse_interpolation_holdout_max_D=interp_error,basis_check_DZ={str(k):v['mu_debye'] for k,v in dz.items()},dipole_derivative_and_energy_curvature=derivatives,fixed_r_inertia_amu_A2=I,fixed_r_measured_frequency_angular_rms_deg=math.degrees(sigma),fixed_r_measured_frequency_linear_transition_dipole_D=abs(derivatives['1']['dipole_D_per_deg'])*math.degrees(sigma),cad_max_sampled_angle_error_deg=d['max_angle_error_deg'],cad_nonmating_collisions=len(d['nonmating_surface_intersections']),optimized_geometry={k:opt[k] for k in ('r_angstrom','theta_deg','energy_Eh','max_internal_gradient','converged')})
(P/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2));print('PASS')
