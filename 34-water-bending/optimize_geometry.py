"""Independent CCSD(T) optimization in three internal coordinates (r1,r2,theta).
Initial H–O bond lengths unequal, angle 110 degrees; no experimental geometry used.
Analytic nuclear gradient, exact internal-coordinate Jacobian, no symmetry constraints.
"""
import json, math, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from pyscf import gto,scf,cc,lib
from pyscf.grad import ccsd_t
lib.num_threads(5)
BOHR=0.529177210903
OUT=Path(__file__).with_name('optimized_geometry.json')
history=[]
def geometry(x):
 r1,r2,th=x
 s,c=math.sin(th/2),math.cos(th/2)
 xyz=np.array([[0,0,0],[r1*s,0,r1*c],[-r2*s,0,r2*c]])
 J=np.zeros((3,3,3))
 J[1,:,0]=[s,0,c];J[2,:,1]=[-s,0,c]
 J[1,:,2]=[r1*c/2,0,-r1*s/2];J[2,:,2]=[-r2*c/2,0,-r2*s/2]
 return xyz,J
def calculate(x):
 t=time.monotonic()
 xyz,J=geometry(x)
 mol=gto.M(atom=list(zip(['O','H','H'],xyz)),unit='Bohr',basis='aug-cc-pvtz',verbose=0)
 mf=scf.RHF(mol);mf.conv_tol=1e-12;mf.conv_tol_grad=1e-8;mf.kernel();assert mf.converged
 m=cc.CCSD(mf);m.conv_tol=1e-11;m.conv_tol_normt=1e-8;m.max_cycle=100
 m.kernel();assert m.converged
 E=float(m.e_tot+m.ccsd_t())
 grad=ccsd_t.Gradients(m).kernel()
 grad_internal=np.einsum('ij,ijk->k',grad,J)
 row=dict(x=x.tolist(),r_angstrom=(x[:2]*BOHR).tolist(),theta_deg=math.degrees(x[2]),energy_Eh=E,gradient_internal=grad_internal.tolist(),cartesian_gradient_Eh_per_bohr=grad.tolist())
 history.append(row);OUT.write_text(json.dumps({'history':history,'converged':False},indent=2))
 print(row['r_angstrom'],row['theta_deg'],E,grad_internal,'sec',round(time.monotonic()-t,2),flush=True)
 return E,grad_internal
if __name__=='__main__':
 x0=np.array([.99/BOHR,1.02/BOHR,math.radians(110)])
 result=minimize(calculate,x0,jac=True,method='BFGS',options={'gtol':2e-6,'maxiter':30,'hess_inv0':np.diag([1.,1.,4.])})
 obj={'method':'all-electron CCSD(T)/aug-cc-pVTZ','pyscf_version':__import__('pyscf').__version__,'history':history,'converged':bool(result.success),'status':str(result.message),'r_angstrom':(result.x[:2]*BOHR).tolist(),'theta_deg':math.degrees(result.x[2]),'energy_Eh':float(result.fun),'max_internal_gradient':float(np.max(np.abs(result.jac)))}
 OUT.write_text(json.dumps(obj,indent=2))
 print(obj['status'],obj['r_angstrom'],obj['theta_deg'],obj['max_internal_gradient'],flush=True)
 assert result.success
