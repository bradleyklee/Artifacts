import json, numpy as np
from pyscf import gto,scf,lib
from pyscf.hessian import thermo
from pathlib import Path
lib.num_threads(4)
r=.957848;theta0=104.5424
def geometry(th,r=r):
 a=np.deg2rad(th/2)
 return [('O',(0,0,0)),('H',(r*np.sin(a),0,r*np.cos(a))),('H',(-r*np.sin(a),0,r*np.cos(a)))]
def mf_at(th,r=r):
 mol=gto.M(atom=geometry(th,r),basis='cc-pvtz',unit='Angstrom',verbose=0)
 mf=scf.RHF(mol).run(conv_tol=1e-10);assert mf.converged
 mu=np.asarray(mf.dip_moment(unit='Debye',verbose=0))
 return mol,mf,mu
mol,mf,mu=mf_at(theta0)
h=mf.Hessian().kernel()
v=thermo.harmonic_analysis(mol,h,exclude_trans=True,exclude_rot=True)
print('frequencies',v['freq_wavenumber'], 'mu',mu,flush=True)
def coords_to_rangle(p):
 a,b=p[1:]-p[0];return np.linalg.norm(a),np.linalg.norm(b),np.degrees(np.arccos(a@b/np.linalg.norm(a)/np.linalg.norm(b)))
mode=v['norm_mode'][np.argmin(v['freq_wavenumber'])]
p=np.array([q[1] for q in geometry(theta0)])
eps=.002
dv=(np.array(coords_to_rangle(p+eps*mode))-np.array(coords_to_rangle(p-eps*mode)))/(2*eps)
print('dR/dangle',dv[:2]/dv[2],flush=True)
# fixed length bending dipole curve, using separate self-consistent electronic ground state
angles=np.linspace(theta0-12,theta0+12,13)
data=[]
for a in angles:
 _,m,u=mf_at(a);data.append([float(a),float(u[2]),float(m.e_tot)]);print(data[-1],flush=True)
Path('legacy_rhf_recomputed.json').write_text(json.dumps({'basis':'RHF/cc-pVTZ','dipole_debye':data,'equilibrium_angle_deg':theta0,'fixed_bond_length_angstrom':r,'harmonic_frequency_cm-1':v['freq_wavenumber'].real.tolist(),'bend_dR_dtheta_angstrom_per_deg':(dv[:2]/dv[2]).tolist(),'equilibrium_dipole_debye':float(mu[2]),'frequency_computation_note':'Hessian at fixed experimental geometry, not fully optimized; approximate harmonic modes.'},indent=2))
