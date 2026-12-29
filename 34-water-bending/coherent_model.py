"""Coupled harmonic normal-mode scale and a two-state coherent bend surrogate.

Force constants from Stillinger (1975), eqs. (2.13--2.14):
https://fhstillinger.github.io/FrankStillingerWebsite/fhspapers/fhspaper79.pdf
Use the measured fundamental separately for phase. The model is not a
self-consistent anharmonic eigenstate calculation.
"""
import json
from pathlib import Path
import numpy as np
from scipy.constants import c, hbar, physical_constants
from scipy.integrate import simpson

P = Path(__file__).resolve().parent
theta0 = 104.5424
r = .9576e-10  # Stillinger's equilibrium distance for normal-mode scale
theta = np.deg2rad(104.5)
u = physical_constants['atomic mass constant'][0]
mH, mO = 1.007825*u, 15.994915*u
# Coordinates s=(dr1+dr2)/sqrt(2), q=r*dtheta, both in metres.
# 10^5 dyn/cm = 100 N/m. K'_r multiplies dr1*dr2.
F = 100*np.array([[8.454-.101, np.sqrt(2)*.228],
                  [np.sqrt(2)*.228, .761]])
G = np.array([[1/mH+(1+np.cos(theta))/mO, -np.sqrt(2)*np.sin(theta)/mO],
              [-np.sqrt(2)*np.sin(theta)/mO, 2/mH+2*(1-np.cos(theta))/mO]])
# Independent Cartesian-gradient construction of the inverse mass matrix.
v1=np.array([np.sin(theta/2),0,np.cos(theta/2)])
v2=np.array([-np.sin(theta/2),0,np.cos(theta/2)])
a1=(np.cos(theta)*v1-v2)/np.sin(theta)
a2=(np.cos(theta)*v2-v1)/np.sin(theta)
B=np.array([np.r_[-(v1+v2),v1,v2]/np.sqrt(2),np.r_[-(a1+a2),a1,a2]])
G_cart=(B*np.repeat([1/mO,1/mH,1/mH],3))@B.T
assert np.allclose(G,G_cart,rtol=1e-12,atol=0)
g,U=np.linalg.eigh(G)
S=(U*np.sqrt(g))@U.T
omega2,L=np.linalg.eigh(S@F@S)
omega=np.sqrt(omega2)
M=S@L@np.diag(np.sqrt(hbar/(2*omega)))
# Fix bend phase so angle matrix element is positive.
if M[1,0]<0: M[:,0]*=-1
angles=np.rad2deg(M[1,:]/r)
stretches=M[0,:]/np.sqrt(2)*1e10
A=float(angles[0])
data=json.loads((P/'correlated.json').read_text())
tz={round(row['theta']-theta0,6):row['mu_debye'] for row in data if row['basis']=='aug-cc-pvtz' and row['field']==.0002}
slope=(tz[1]-tz[-1])/2
mu0=tz[0]
f=1594.7*100*c

def density(y,coherence):
    return np.exp(-y*y/2)/np.sqrt(2*np.pi)*(1+y*y+2*y*coherence)/2

# Independently integrate the normalized ground/excited wavefunctions and
# their superposed density. y=(theta-theta0)/A. Harmonic real-line surrogate.
y=np.linspace(-12,12,24001)
g0=np.exp(-y*y/4)/(2*np.pi)**.25
g1=y*g0
assert abs(simpson(g0*g0,x=y)-1)<1e-12
assert abs(simpson(g1*g1,x=y)-1)<1e-12
assert abs(simpson(g0*g1,x=y))<1e-12
assert abs(simpson(y*g0*g1,x=y)-1)<1e-12
errs=[]
for phase in np.linspace(0,2*np.pi,73):
    k=np.cos(phase)
    p=abs((g0+np.exp(-1j*phase)*g1)/np.sqrt(2))**2
    assert np.max(abs(p-density(y,k)))<1e-14
    err=[abs(simpson(p,x=y)-1),abs(simpson(y*p,x=y)-k),
         abs(simpson((mu0+slope*A*y)*p,x=y)-(mu0+slope*A*k))]
    mid=len(y)//2
    err.append(abs(simpson(p[mid:],x=y[mid:])-simpson(p[:mid+1],x=y[:mid+1])-np.sqrt(2/np.pi)*k))
    errs.append(err)
assert np.max(errs)<1e-10
result=dict(model='equal coherent harmonic bend superposition, measured phase frequency',
    theta0_deg=theta0, amplitude_deg=A, angle_extrema_deg=[theta0-A,theta0+A],
    harmonic_wavenumbers_cm_1=(omega/(2*np.pi*c*100)).tolist(),
    signed_angular_transition_deg=angles.tolist(),
    angular_ground_rms_deg=float(np.linalg.norm(angles)),
    each_bond_transition_A=stretches.tolist(),
    bend_radial_excursion_A=abs(float(stretches[0])),
    measured_fundamental_cm_1=1594.7, beat_THz=f/1e12, physical_period_fs=1e15/f,
    display_period_s=3, mu0_D=mu0, fixed_r_dipole_slope_D_per_deg=slope,
    linearized_dipole_amplitude_D=abs(slope*A),
    dipole_expectation_extrema_D=[mu0-abs(slope*A),mu0+abs(slope*A)],
    quadrature_max_abs_errors=dict(zip(['normalization','mean_y','mean_dipole_D','left_right_imbalance'],np.max(errs,axis=0).tolist())))
if __name__=='__main__':
    (P/'coherent_model.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2)); print('PASS')
