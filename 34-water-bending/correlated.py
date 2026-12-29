"""Compute fixed-r water dipoles by central differences of all-electron CCSD(T) energies."""
import os, json, math, time
from pathlib import Path
from pyscf import gto, scf, cc, lib
import numpy as np
lib.num_threads(5)
theta0=104.5424
r=.957848
DEBYE=2.541746473
def solve(theta,basis,F):
 a=math.radians(theta/2)
 mol=gto.M(atom=[('O',(0,0,0)),('H',(r*math.sin(a),0,r*math.cos(a))),('H',(-r*math.sin(a),0,r*math.cos(a)))],basis=basis,unit='Angstrom',verbose=0)
 mf=scf.RHF(mol);mf.conv_tol=1e-12;mf.conv_tol_grad=1e-8
 h=mf.get_hcore();z=mol.intor_symmetric('int1e_r',comp=3)[2]
 mf.get_hcore=lambda *args: h+F*z
 mf.kernel();assert mf.converged
 mycc=cc.CCSD(mf);mycc.conv_tol=1e-11;mycc.conv_tol_normt=1e-8;mycc.max_cycle=100
 mycc.kernel();assert mycc.converged
 et=mycc.ccsd_t()
 E=float(mycc.e_tot+et-F*np.dot(mol.atom_charges(),mol.atom_coords()[:,2]))
 hf=float(mf.e_tot-F*np.dot(mol.atom_charges(),mol.atom_coords()[:,2]))
 return E,hf
def pair(theta,basis,F):
 t=time.monotonic()
 ep,hp=solve(theta,basis,F);em,hm=solve(theta,basis,-F)
 row=dict(theta=theta,basis=basis,field=F,energy_plus=ep,energy_minus=em,mu_debye=(em-ep)/(2*F)*DEBYE,hf_mu_debye=(hm-hp)/(2*F)*DEBYE)
 print(row,'sec',round(time.monotonic()-t,2),flush=True)
 return row
def main():
 out=Path(__file__).with_name('correlated.json')
 rows=json.loads(out.read_text()) if out.exists() else []
 todo=[('aug-cc-pvtz',theta0+x,.0002) for x in (0,-10,10,-5,5,-2,2,-1,1,-7.5,7.5)]
 todo += [('aug-cc-pvtz',theta0,.0001)]
 todo += [('aug-cc-pvdz',theta0+x,.0002) for x in (0,-10,10,-1,1)]
 for basis,theta,F in todo:
  if any(row['basis']==basis and row['theta']==theta and row['field']==F for row in rows):continue
  rows.append(pair(theta,basis,F));out.write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
