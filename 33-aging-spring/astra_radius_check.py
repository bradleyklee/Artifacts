"""Astra's v10 referee experiment. Run with Python 3, NumPy and SciPy.
Time is in units of 1/omega0. Rows act on the initial pair (X0,v0).
Only the independent reference answer uses Bessel functions.
"""
from math import factorial
import json
from pathlib import Path
from scipy.optimize import brentq
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import jv

def test(g=0.08, step=4, end=240, order=8):
    """Propagate coefficient equations instead of taking numerical derivatives."""
    assert end % step == 0 and g > 0
    # The two columns represent independent initial phases.
    y = np.zeros((order+1, 2, 2))
    y[0] = np.eye(2)
    mass = 0.0
    for a in range(0, end, step):
        # Interpolate 1/sqrt(omega) linearly. Leading WKB is exact per cell.
        def ref(t):
            return (np.exp(g*a/2)*(1+(t-a)*np.expm1(g*step/2)/step))**-4
        def diff(t):
            return np.exp(-2*g*t)-ref(t)
        mass += quad(lambda t: (1+t)*abs(diff(t)), a, a+step)[0]
        def ode(t, u):
            z = u.reshape(y.shape)
            f = np.empty_like(z)
            f[:, 0] = z[:, 1]
            f[:, 1] = -ref(t)*z[:, 0]
            f[1:, 1] -= diff(t)*z[:-1, 0]
            return f.ravel()
        sol = solve_ivp(ode, [a, a+step], y.ravel(), method='DOP853',
                        rtol=1e-12, atol=1e-15)
        assert sol.success, sol.message
        y = sol.y[:, -1].reshape(y.shape)
    tail = np.exp(-2*g*end)*((1+end)/(2*g)+1/(2*g)**2)
    c = np.array([-jv(1, 1/g), jv(0, 1/g)])
    print('mass', mass, 'tail', tail, 'exact C', np.linalg.norm(c))
    print('order C vector_error truncation_plus_tail_bound')
    rows = []
    for n, row in enumerate(y[:, 1].cumsum(axis=0)):
        error=float(np.linalg.norm(c-row))
        bound=mass**(n+1)/factorial(n+1)+tail
        print(n, np.linalg.norm(row), error, bound)
        rows.append(dict(order=n,C=float(np.linalg.norm(row)),c=row.tolist(),vector_error=error,analytic_bound=bound))
    assert rows[4]['vector_error'] < 1e-8
    # Check the tuned stationary release and intentional velocity control.
    s=brentq(lambda x:x*np.cos(x)-np.sin(x),4,4.7,xtol=1e-14)
    b=float(np.sin(s)/s)
    def rhs(t,y):
        q,v=y.reshape(2,2)
        return np.array([v,-(1+t/s)**-4*q]).ravel()
    sol=solve_ivp(rhs,(0,2000),np.eye(2).ravel(),method='DOP853',rtol=1e-12,atol=1e-13)
    assert sol.success
    end_state=sol.y[:,-1].reshape(2,2)
    assert abs(end_state[0,0]-1/b)<1e-4 and abs(end_state[1,1]-b)<2e-5
    result=dict(benchmark=dict(g=g,cell_width=step,end=end,B=mass,tail=tail,exact_C=float(np.linalg.norm(c)),exact_c=c.tolist(),rows=rows),tuned_inverse_fourth=dict(s=s,b=b,position_multiplier=1/b,finite_time=2000,propagated_state=end_state.tolist()),note='Floating-point integration and quadrature errors are not covered by the analytic truncation bound.')
    (Path(__file__).resolve().parent/'astra_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
    # Floating integration errors are outside the analytic bound.

if __name__ == '__main__':
    test()
