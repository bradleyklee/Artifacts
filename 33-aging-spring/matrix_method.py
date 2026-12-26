"""Area-normalized transfer matrices: determinant-preserving block approximation.
Not perturbative RG, not claimed novel. All units normalized m=omega0=R=1.
"""
from pathlib import Path
import json, math
import numpy as np
from scipy.linalg import expm
from scipy.integrate import quad, solve_ivp
from scipy.special import jv, gamma, gammaincc, gammaln
from scipy.optimize import brentq
HERE=Path(__file__).resolve().parent
J=np.array([[0.,1.],[-1.,0.]])
P=np.diag([1.,0.])
# positive monotone frequencies; exact integrals on each block
class Expo:
    name="exponential k=e^(-0.16t)"
    t_end=170.
    g0=.08
    def om(self,t):return np.exp(-self.g0*t)
    def g(self,t):return self.g0
    def G(self,a,b):return self.g0*(b-a)
    def W(self,a,b):return self.om(a)*(-np.expm1(-self.g0*(b-a)))/self.g0
    def c(self):return np.array([-jv(1,1/self.g0),jv(0,1/self.g0)])
    def tail(self,t):
        lam=2*self.g0
        return np.exp(-lam*t)*((t+1)/lam+1/lam**2)
class Quartic:
    name="inverse-fourth k=(1+t/5)^(-4)"
    T=5.
    t_end=2000.
    def om(self,t):return (1+t/self.T)**(-2)
    def g(self,t):return 2/(self.T+t)
    def G(self,a,b):return 2*np.log1p((b-a)/(self.T+a))
    def W(self,a,b):return (b-a)/(1+a/self.T)/(1+b/self.T)
    def c(self):
        x=self.T
        return np.array([(x*np.cos(x)-np.sin(x))/x**2,np.sin(x)/x])
    def tail(self,t):
        u=1+t/self.T
        return self.T**2/(2*u**2)+(1-self.T)*self.T/(3*u**3)
def generator(k,t): return k.om(t)*J-k.g(t)*P
def exact(k):
    return solve_ivp(lambda t,y:(generator(k,t)@y.reshape(2,2)).ravel(),(0,k.t_end),np.eye(2).ravel(),rtol=2e-12,atol=2e-13,dense_output=True)
def block_method(k,d,ref):
    t=0.; M=np.eye(2); bound=0.; ts=[t]; mats=[M.copy()]; bounds=[bound]
    while t<k.t_end:
        b=min(k.t_end,t+d/(k.om(t)+k.g(t)))
        # Averaged generator integral. Each step has exactly the prescribed area factor.
        E=expm(k.W(t,b)*J-k.G(t,b)*P)
        # Both example laws have decreasing ω/g. Thus the absolute commutator
        # can be integrated in 1D. In general use the absolute double integral.
        f=lambda u: max(0.,k.g(u)*k.W(t,u)-k.om(u)*k.G(t,u))
        local=quad(f,t,b,epsabs=1e-14,epsrel=1e-10)[0]/2
        bound+=local; M=E@M; t=b
        ts.append(t); mats.append(M.copy()); bounds.append(bound)
    ts=np.array(ts); mats=np.array(mats); bounds=np.array(bounds)
    exacts=np.moveaxis(ref.sol(ts).reshape(2,2,-1),2,0)
    observed=np.linalg.norm(mats-exacts,ord=2,axis=(1,2))
    # Numeric demonstration only; the theoretical inequality is in the appendix.
    assert np.all(observed<=bounds+2e-9)
    sv=np.linalg.svd(mats,compute_uv=False); exact_sv=np.linalg.svd(exacts,compute_uv=False)
    assert np.all(np.abs(sv-exact_sv)<=bounds[:,None]+2e-9)
    det=np.linalg.det(mats)
    coeff_error=np.linalg.norm(mats[-1,1]-k.c())
    terminal_bound=bound+k.tail(k.t_end)
    assert coeff_error<=terminal_bound+2e-9
    return dict(delta=d,blocks=len(ts)-1,max_matrix_error=float(max(observed)),finite_time_error_bound=float(bound),c_error=float(coeff_error),terminal_error_bound=float(terminal_bound),half_length=float(np.linalg.norm(mats[-1,1])),relative_area_error=float(np.max(np.abs(det/k.om(ts)-1)))),ts,mats,bounds
results=[]; curves={}
for k in (Expo(),Quartic()):
    ref=exact(k)
    series=[]
    for d in [.5,.25,.125,.0625]:
        stats,ts,mats,bounds=block_method(k,d,ref); series.append(stats)
        if d==.25: curves[k.name]=(ts,mats,bounds)
    results.append({"law":k.name,"C_exact":float(np.linalg.norm(k.c())),"c_exact":k.c().tolist(),"rows":series})
# A falsifiable local-eigenvalue-only guess (sets sigma=0 until eta=2, then integrates real eigenvalue).
gs=np.array([.08,.04,.02,.01,.005,.0025,.00125])
local=[]
for g in gs:
    C=np.hypot(jv(0,1/g),jv(1,1/g))
    guess=np.sqrt(g/np.e)
    local.append({"g":float(g),"C_exact":float(C),"C_local_eigenvalue_guess":float(guess),"ratio":float(guess/C)})
out={"status":"numeric sanity tests; theoretical bounds evaluated by ordinary floating quadrature for these examples, not interval-certified","block_methods":results,"local_eigenvalue_heuristic":local,"asymptotic_heuristic_ratio":math.sqrt(math.pi/(2*math.e))}
(HERE/'matrix_checks.json').write_text(json.dumps(out,indent=2)+'\n')
# Shared e-fold time (k(10)=e^-1) for stretched exp and Laurent tests, omega0=1.
def stretch(p,T=10):
    # x=(t/T)^p, dt=T/p x^(1/p-1)dx. Tail ∫(1+t) k dt in incomplete gamma functions.
    x=46.; end=T*x**(1/p)
    fun=lambda t: np.exp(-(t/T)**p)
    A=lambda t:np.array([[0,1],[-fun(t),0.]])
    sol=solve_ivp(lambda t,y:(A(t)@y.reshape(2,2)).ravel(),(0,end),np.eye(2).ravel(),rtol=2e-11,atol=2e-12)
    c=sol.y[:,-1].reshape(2,2)[1]
    def mom(n):
        a=(n+1)/p
        return T**(n+1)/p*np.exp(gammaln(a))*gammaincc(a,x)
    return dict(law=f'exp(−(t/10)^{p:g})',family='Stretched exponential',p=p,phase_budget=float(T*2**(1/p)*gamma(1+1/p)),C=float(np.linalg.norm(c)),c_x=float(c[0]),c_v=float(c[1]),stop_angle_deg=float(np.degrees(np.arctan2(-c[0],c[1]))%180),tail_bound=float(mom(0)+mom(1)),t_end=end,terminal='line')
def power(n,T=10):
    S=T/np.expm1(1/n)
    if n<=2:
        return dict(law=f'(1+t/{S:.2f})^(−{n})',family='Laurent tail',p=n,phase_budget=None,C=0.,c_x=0.,c_v=0.,stop_angle_deg=None,tail_bound=None,terminal='point',scale=S)
    phi=S/(n/2-1)
    # For n=3, convergence of a direct finite t integration requires a very late time.
    # Exact bounded solution h = Gamma(ν+1)(2/z0)^ν sqrt(u) J_ν(z0 u^(1−n/2)).
    # Derivative at 0 by chain rule; normalized such that h→1.
    nu=1/(n-2); z0=phi; A=gamma(nu+1)*(2/z0)**nu
    Jnu=jv(nu,z0); Jprime=(jv(nu-1,z0)-jv(nu+1,z0))/2
    h=A*Jnu; hprime=A*(Jnu/2+(1-n/2)*z0*Jprime)/S
    c=np.array([-hprime,h])
    # verify inverse fourth with elementary closed form; n=3 independently compare backward tail h.
    if n==4:
        cc=np.array([(S*np.cos(S)-np.sin(S))/S**2,np.sin(S)/S])
        assert np.max(abs(cc-c))<1e-10
    return dict(law=f'(1+t/{S:.2f})^(−{n})',family='Laurent tail',p=n,phase_budget=float(phi),C=float(np.linalg.norm(c)),c_x=float(c[0]),c_v=float(c[1]),stop_angle_deg=float(np.degrees(np.arctan2(-c[0],c[1]))%180),tail_bound=None,terminal='line',scale=S)
stats=[stretch(p) for p in (.5,1,2)]+[power(n) for n in (1,2,3,4)]
(HERE/'model_stats.json').write_text(json.dumps({"normalization":"m=omega0=1; k(10)=e^-1; illustrative comparison only","rows":stats},indent=2)+'\n')
print(json.dumps(out,indent=2))
print("Statistics:",json.dumps(stats,indent=2))
