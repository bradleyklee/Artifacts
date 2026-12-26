import json, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from scipy.integrate import solve_ivp
from scipy.special import jv
HERE=Path(__file__).resolve().parent
SPEC=json.loads((HERE/'figures.json').read_text())
OUT=HERE/'figures'; OUT.mkdir(exist_ok=True)
p=SPEC['palette']; ink=p['ink']; paper=p['paper']; blue=p['positive']; rust=p['negative']; green=p['stop']; grey=p['neutral']; gold=p['accent']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'text.color':ink,'axes.edgecolor':grey,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','svg.fonttype':'path','pdf.fonttype':42})
B=SPEC['benchmark']; gamma=B['gamma']; R=B['R']; end=B['t_end']; t=np.linspace(0,end,3001)
omega=lambda t: np.exp(-gamma*np.asarray(t))
def ode(s,y,damped=False):
    A=np.array([[0,1],[-1,-gamma]]) if damped else np.array([[0,1],[-np.exp(-2*gamma*s),0]])
    return (A@y.reshape(2,2)).ravel()
sol=solve_ivp(ode,(0,end),np.eye(2).ravel(),rtol=2e-11,atol=2e-12,dense_output=True,max_step=.12)
ds=solve_ivp(lambda s,y:ode(s,y,True),(0,end),np.eye(2).ravel(),rtol=2e-11,atol=2e-12,dense_output=True,max_step=.12)
def phys(s):
    x=sol.sol(s); return x.reshape((2,2)+np.shape(s))
def dil(s):
    x=phys(s).copy(); x[0]*=omega(s); return x
M=dil(t); damp=ds.sol(t).reshape(2,2,-1)
# Exponential exact bounded h=J0(omega/gamma); derivative h'=omega*J1(omega/gamma)
c=np.array([-jv(1,1/gamma),jv(0,1/gamma)])
C=np.linalg.norm(c)
phi=np.arctan2(c[1],c[0]); angles=phi+np.pi/2+np.arange(12)*np.pi/6
Z=np.vstack([np.cos(angles),np.sin(angles)])
terminal=c@Z
colors=[green if abs(a)<1e-10 else blue if a>0 else rust for a in terminal]
circle=np.array([np.cos(np.linspace(0,2*np.pi,361)),np.sin(np.linspace(0,2*np.pi,361))])
def save(fig,name):
    fig.savefig(OUT/(name+'.svg'),facecolor=paper,transparent=False)
    fig.savefig(OUT/(name+'.pdf'),facecolor=paper,transparent=False)
    plt.close(fig)
def plane(ax,lim=1.12,xlabel='X',ylabel='v',equal=True):
    ax.set_facecolor(paper); ax.axhline(0,color=grey,lw=.65); ax.axvline(0,color=grey,lw=.65)
    ax.spines[['left','bottom']].set_visible(False); ax.tick_params(length=0,labelsize=7)
    if equal: ax.set_aspect('equal',adjustable='box')
    ax.set(xlim=(-lim,lim),ylim=(-lim,lim),xlabel=xlabel,ylabel=ylabel)
    ax.set_xticks([-1,0,1] if lim>1 else [-lim,0,lim]); ax.set_yticks([-1,0,1] if lim>1 else [-lim,0,lim]); ax.set_axisbelow(True)
def base_fig(w,h):
    return plt.figure(figsize=(w,h),facecolor=paper)
# P1: same initial ensemble, separate zoom of terminal motion.
fig=base_fig(7.4,2.9); axs=fig.subplots(1,3,gridspec_kw={'width_ratios':[1,1,.76]})
fig.subplots_adjust(left=.055,right=.98,bottom=.18,top=.86,wspace=.30)
for ax,mat,xlabel,title in zip(axs[:2],[damp,M],['q (physical)','X = ωq (dilated)'],['DAMPED','AGING']):
    plane(ax,xlabel=xlabel); ax.set_title(title,fontsize=11,pad=8)
    ax.plot(*circle,ls=(0,(4,3)),color=grey,lw=1.2,zorder=2)
    for j in range(12):
        xy=np.einsum('ijt,j->it',mat,Z[:,j]); ax.plot(*xy,lw=.58,color=colors[j],alpha=.62)
    for tt0 in [10,26,55]:
        idx=np.argmin(abs(t-tt0)); ax.plot(*(mat[:,:,idx]@circle),color=ink,alpha=.5,lw=.75)
    ax.scatter(*Z,c=colors,s=15,zorder=5,edgecolor=paper,linewidth=.4)
axs[0].scatter([0],[0],c=ink,s=24,zorder=9)
axs[0].text(.06,.04,'point limit',transform=axs[0].transAxes,fontsize=9,weight='bold',color=ink,bbox=dict(fc=paper,ec='none',alpha=.9,pad=1))
axs[1].plot([0,0],[-C,C],color=ink,lw=3,solid_capstyle='round',zorder=6)
axs[1].add_patch(plt.Rectangle((-.27,-.27),.54,.54,fill=False,edgecolor=gold,lw=1.0,ls='--'))
axs[1].text(.04,.04,'line limit',transform=axs[1].transAxes,fontsize=9,weight='bold',color=ink,bbox=dict(fc=paper,ec='none',alpha=.9,pad=1))
ax=axs[2];plane(ax,lim=.27,xlabel='X (zoom)',ylabel='v')
ax.set_xticks([-.2,0,.2]);ax.set_yticks([-.2,0,.2]);ax.set_title('LINE • CLOSE-UP',fontsize=10,pad=8)
for j in range(12):
    xy=np.einsum('ijt,j->it',M,Z[:,j]); sel=t>=25
    ax.plot(*xy[:,sel],lw=.92,color=colors[j],alpha=.8)
ax.plot([0,0],[-C,C],c=ink,lw=3.2,solid_capstyle='round',zorder=4);ax.scatter(np.zeros(12),terminal,c=colors,s=20,zorder=6,edgecolor=paper,linewidth=.5)
save(fig,'point_line')
# P2: common scales within each row, just beginning and late.
fig=base_fig(7.2,3.4); axs=fig.subplots(2,2)
fig.subplots_adjust(left=.08,right=.96,bottom=.12,top=.84,wspace=.29,hspace=.85)
times=[0,45]; qlim=1.12*max(np.linalg.norm(phys(tt)[0]) for tt in times)
for col,tt in enumerate(times):
    ph=phys(tt); di=dil(tt)
    for row,(mat,lim) in enumerate([(ph,qlim),(di,1.12)]):
        ax=axs[row,col];ax.set_facecolor(paper);ax.spines[['left','bottom']].set_visible(False)
        ax.axhline(0,color=grey,lw=.6); ax.axvline(0,color=grey,lw=.6)
        ax.set(xlim=(-lim,lim),ylim=(-1.12,1.12));ax.tick_params(length=0,labelsize=7)
        ax.set_xticks([-lim/1.12,0,lim/1.12],labels=[f'{-lim/1.12:.2g}','0',f'{lim/1.12:.2g}']);ax.set_yticks([-1,0,1])
        pts=mat@circle;ax.fill(*pts,color=blue,alpha=.19);ax.plot(*pts,color=ink,lw=1.5)
        z=mat@Z;ax.scatter(*z,c=colors,s=19,edgecolor=paper,lw=.45,zorder=3)
        if row==1:ax.set_aspect('equal',adjustable='box')
        ax.set_xlabel('q' if row==0 else 'X',fontsize=9,labelpad=0)
        ax.set_ylabel('p' if row==0 else 'v',fontsize=9)
        ratio=1 if row==0 else omega(tt)
        ax.text(.03,.97,'area × '+f'{ratio:.3g}',transform=ax.transAxes,ha='left',va='top',fontsize=8,color=ink,bbox=dict(fc=paper,ec='none',alpha=.95,pad=1))
    axs[0,col].set_title('INITIAL' if col==0 else f'LATE • t={tt}',fontsize=10,pad=6)
fig.text(.065,.95,'CANONICAL (q,p) • conserved area',fontsize=11,weight='bold',color=ink)
fig.text(.065,.46,'DILATED (X,v) • shrinking drawn area',fontsize=11,weight='bold',color=ink)
save(fig,'area')
# P3
svals=np.linalg.svd(np.moveaxis(M,2,0),compute_uv=False)
U,_,_=np.linalg.svd(np.moveaxis(M,2,0))
alpha=np.degrees(np.arctan2(np.abs(U[:,1,0]),np.abs(U[:,0,0])))
ra=np.sqrt(omega(t)); eta=gamma/omega(t)
fig=base_fig(7.2,3.05); axs=fig.subplots(1,2,gridspec_kw={'width_ratios':[1.4,1]})
fig.subplots_adjust(left=.10,right=.965,bottom=.19,top=.88,wspace=.34)
ax=axs[0]; ax.set_facecolor(paper); ax.semilogy(t,svals[:,0],color=blue,lw=2,label='L • major'); ax.semilogy(t,ra,color=grey,lw=1.7,ls='--',label='rA • WKB radius'); ax.semilogy(t,svals[:,1],color=rust,lw=2,label='S • minor')
cross=np.log(2/gamma)/gamma
ax.axvline(cross,color=gold,ls=':',lw=1.3); ax.text(cross+3,0.75,'η = 2',fontsize=8,color=gold)
ax.set(xlim=(0,135),ylim=(1e-5,1.2),xlabel='physical time t',ylabel='principal radius'); ax.grid(axis='y',color=grey,alpha=.25)
ax.legend(loc='lower left',frameon=False,fontsize=8); ax.set_title('Exact axes vs. circular prediction',fontsize=10)
ax=axs[1]; ax.set_facecolor(paper); ax.plot(t[1:],alpha[1:],c=blue,lw=.85); ax.axvline(cross,c=gold,ls=':',lw=1.3); ax.axhline(90,c=grey,ls='--',lw=.7)
ax.set(xlim=(0,135),ylim=(-4,99),xlabel='physical time t',ylabel='angle from X (degrees)'); ax.set_yticks([0,45,90]); ax.set_title('Major axis becomes vertical',fontsize=10); ax.grid(axis='y',color=grey,alpha=.25)
save(fig,'split')
# P4 projection schematic
fig=base_fig(7.2,3.05)
ax=fig.add_axes([.023,.077,.69,.85]); ax.set_aspect('equal'); ax.set_xlim(-1.4,3.35); ax.set_ylim(-1.27,1.29); ax.axis('off')
theta=np.pi/6; cc=np.array([np.cos(theta),np.sin(theta)]); stop=np.array([-cc[1],cc[0]])
ang=theta+np.pi/2+np.arange(12)*np.pi/6; zz=np.vstack([np.cos(ang),np.sin(ang)]); vv=cc@zz
cols=[green if abs(a)<1e-10 else blue if a>0 else rust for a in vv]
tt=np.linspace(theta-np.pi/2,theta+np.pi/2,200); ax.fill(np.r_[0,np.cos(tt),0],np.r_[0,np.sin(tt),0],color=blue,alpha=.14)
tt+=np.pi; ax.fill(np.r_[0,np.cos(tt),0],np.r_[0,np.sin(tt),0],color=rust,alpha=.14)
ax.plot(*circle,color=ink,lw=1.4); ax.plot([-1.12,1.12],[0,0],color=grey,lw=.65); ax.plot([0,0],[-1.1,1.1],color=grey,lw=.65)
ax.text(1.12,-.12,'X₀',ha='right',fontsize=8.5); ax.text(.08,1.07,'v₀',fontsize=8.5)
ax.plot(*np.column_stack([-stop,stop]),c=green,lw=1.75,ls='--')
ax.text(-1.35,.67,'zero terminal\nvelocity',fontsize=8,color=green,ha='left',va='center',bbox=dict(fc=paper,ec='none',pad=1))
ax.arrow(0,0,*cc*.70,width=.008,head_width=.075,head_length=.075,fc=ink,ec=ink,length_includes_head=True); ax.text(.61,.37,'c',fontsize=9,weight='bold')
xout=2.38; ax.plot([xout,xout],[-1,1],c=ink,lw=2.8,solid_capstyle='round')
for z,val,col in zip(zz.T,vv,cols):
    ax.plot([z[0],xout],[z[1],val],color=col,alpha=.8 if abs(val-.5)<1e-9 else .24,lw=1.2 if abs(val-.5)<1e-9 else .65,zorder=1)
    ax.scatter(*z,c=col,s=30,zorder=4,edgecolor=paper,lw=.6)
ax.text(stop[0]-.10,stop[1]+.09,'A',color=green,ha='right',weight='bold',fontsize=9)
ax.text(-stop[0]+.04,-stop[1]-.13,'B',color=green,ha='left',weight='bold',fontsize=9)
for val in sorted(set(np.round(vv,8))):
    col=green if abs(val)<1e-9 else blue if val>0 else rust
    ax.scatter([xout],[val],c=col,s=27,zorder=4,edgecolor=paper,lw=.6)
    label='0' if abs(val)<1e-9 else ('+' if val>0 else '−')+('RC' if abs(val)>.99 else '0.866 RC' if abs(val)>.8 else '0.5 RC')
    ax.text(xout+.12,val,label,va='center',fontsize=8,color=col)
ax.text(0,-1.24,'Starts at t = 0',ha='center',weight='bold',fontsize=9.5)
ax.text(xout,-1.24,'Final velocity',ha='center',weight='bold',fontsize=9.5)
ax.text(1.52,1.11,'linear map',ha='center',fontsize=9,weight='bold')
ax.text(1.52,.62,'same output',ha='center',fontsize=7.8,color=blue,bbox=dict(fc=paper,ec='none',pad=1.0))
# Explicit comparison for the *stopping subset only*; not a path in time.
bx=fig.add_axes([.755,.10,.235,.80]);bx.axis('off');bx.set(xlim=(-1.25,1.25),ylim=(-1.2,1.2))
bx.text(0,1.16,'Where A and B end',ha='center',fontsize=9.2,weight='bold',color=green)
bx.text(0,.82,'Physical (q,v)',ha='center',fontsize=8.4,weight='bold')
bx.plot([-1.1,1.1],[.44,.44],c=grey,lw=.7); bx.plot([0,0],[.13,.70],c=grey,lw=.7)
bx.plot([-.80,.80],[.44,.44],c=green,lw=2.2)
bx.scatter([-.8,.8],[.44,.44],s=36,c=green,edgecolor=paper,zorder=4)
bx.text(-.8,.55,'A',ha='center',fontsize=8,weight='bold',color=green); bx.text(.8,.55,'B',ha='center',fontsize=8,weight='bold',color=green)
bx.text(-.8,.24,'−Q',ha='center',fontsize=8.3);bx.text(.8,.24,'+Q',ha='center',fontsize=8.3)
bx.text(0,.01,'Q = R/(ω₀C)',ha='center',fontsize=8.4)
bx.text(0,-.32,'Dilated (X,v)',ha='center',fontsize=8.4,weight='bold')
bx.plot([-1.1,1.1],[-.72,-.72],c=grey,lw=.7);bx.plot([0,0],[-1.0,-.47],c=grey,lw=.7)
bx.scatter([0],[-.72],s=42,c=green,edgecolor=paper,zorder=4)
bx.text(0,-1.07,'A and B → (0,0)',ha='center',fontsize=8.2,color=green)
save(fig,'io')
# P5: one fixed schedule per panel; three initial-energy circles in each.
from scipy.optimize import brentq
root=brentq(lambda x:x*np.cos(x)-np.sin(x),4.,4.8)
fig=base_fig(7.2,3.5)
gs=fig.add_gridspec(2,3,height_ratios=[1.25,1],left=.125,right=.97,bottom=.12,top=.91,hspace=.59,wspace=.30)
def coeff(x):return np.array([(x*np.cos(x)-np.sin(x))/x**2,np.sin(x)/x])
for col,ss in enumerate([2.2,root,5.5]):
    ax=fig.add_subplot(gs[0,col]);ax.set_aspect('equal');ax.set(xlim=(-1.15,1.15),ylim=(-1.15,1.15));ax.axis('off')
    c0=coeff(ss);ang=np.arctan2(c0[1],c0[0]); stop0=np.array([-np.sin(ang),np.cos(ang)])
    tt=np.linspace(ang-np.pi/2,ang+np.pi/2,180);ax.fill(np.r_[0,np.cos(tt),0],np.r_[0,np.sin(tt),0],color=blue,alpha=.16)
    tt+=np.pi;ax.fill(np.r_[0,np.cos(tt),0],np.r_[0,np.sin(tt),0],color=rust,alpha=.16)
    for rr in [.42,.72,1.0]:
        ax.plot(*(rr*circle),c=gold if col==1 else ink,lw=1.65 if rr==1 and col==1 else .9,alpha=1 if rr==1 else .65)
    ax.axvline(0,c=grey,lw=.65);ax.plot([-1.1,1.1],[0,0],ls=':',c=ink,lw=1.0)
    ax.plot(*np.column_stack([-stop0,stop0]),c=green,lw=1.8,ls='--')
    for rr in [.42,.72,1.0]:
        ax.scatter(*np.column_stack([-rr*stop0,rr*stop0]),c=green,s=25,zorder=6,edgecolor=paper,lw=.55)
    cc='s = 4.493… • tuned' if col==1 else f's = {ss:.1f}'
    ax.set_title(cc,fontsize=10,color=gold if col==1 else ink)
    if col!=1: ax.scatter([-1,1],[0,0],c=[blue if -c0[0]>0 else rust,blue if c0[0]>0 else rust],s=32,zorder=5,edgecolor=paper)
    ax.text(0.06,1.07,'v₀',fontsize=8);ax.text(1.14,-.16,'X₀',ha='right',fontsize=8)
ax=fig.add_subplot(gs[1,:]);ax.set_facecolor(paper)
xx=np.linspace(.15,8.2,500);cx=coeff(xx)[0]
ax.plot(xx,cx,c=ink,lw=1.8);ax.axhline(0,c=grey,lw=.7);ax.axvline(root,c=gold,ls='--',lw=1.2)
ax.scatter([2.2,root,5.5],[coeff(2.2)[0],0,coeff(5.5)[0]],c=[rust,gold,blue],s=34,zorder=4)
ax.annotate('first tuned rate',xy=(root,0),xytext=(root+.5,-.20),arrowprops=dict(arrowstyle='->',color=gold,lw=.9),color=gold,fontsize=8.5)
ax.set(xlim=(0,8),xlabel='schedule parameter s = ω₀T',ylabel='a/ω₀');ax.set_title('Stationary release coefficient changes sign',fontsize=10,pad=4);ax.grid(axis='y',alpha=.15)
save(fig,'tuning')
# P6: energy split and local eigenvalues, independent analytic block fit check.
fig=base_fig(7.2,3.0); ax1,ax2=fig.subplots(1,2)
fig.subplots_adjust(left=.11,right=.98,bottom=.19,top=.86,wspace=.35)
ax1.set_facecolor(paper);ax1.semilogy(t,svals[:,0]**2,color=blue,lw=2,label='E+ / E₀');ax1.semilogy(t,svals[:,1]**2,color=rust,lw=2,label='E− / E₀');ax1.semilogy(t,omega(t),c=grey,ls='--',lw=1.4,label='geometric mean')
ax1.set(xlim=(0,110),ylim=(1e-7,1.2),xlabel='physical time t',ylabel='remaining energy fraction');ax1.set_title('One initial energy, two extremes',fontsize=10)
ax1.legend(loc='lower left',frameon=False,fontsize=8);ax1.grid(axis='y',alpha=.15)
ax2.set_facecolor(paper); tt=t[t<=110]; om=omega(tt)
eig=np.sqrt(np.abs(gamma**2/4-om**2))/(om+gamma/2); ax2.plot(tt[om>gamma/2],eig[om>gamma/2],c=blue,lw=1.8,label='imaginary magnitude')
ax2.plot(tt[om<=gamma/2],eig[om<=gamma/2],c=rust,lw=2,label='real magnitude')
ax2.axvline(cross,c=gold,ls=':',lw=1.2);ax2.text(cross-2,.065,'η = 2',ha='right',fontsize=8.5,color=gold)
ax2.set(xlim=(0,110),ylim=(0,1.06),xlabel='physical time t',ylabel=r'$|\lambda|/(\omega+g/2)$');ax2.set_title('Rotation → local squeezing',fontsize=10);ax2.legend(frameon=False,fontsize=8,loc='lower right')
save(fig,'outlook')
# P6: same e-fold stiffness time, no requirement of a special function.
stats=json.loads((HERE/'model_stats.json').read_text())['rows']
fig=base_fig(7.2,2.6);axs=fig.subplots(1,2)
fig.subplots_adjust(left=.10,right=.98,bottom=.19,top=.85,wspace=.32)
tt=np.linspace(0,75,350)
for rr,col in zip(stats[:3],[gold,blue,rust]):
    axs[0].semilogy(tt,np.exp(-(tt/10)**rr['p']),c=col,lw=2,label=f'p={rr["p"]:g}')
for rr,col in zip(stats[3:],[grey,gold,blue,rust]):
    axs[1].semilogy(tt,(1+tt/rr['scale'])**(-rr['p']),c=col,lw=1.85,label=f'n={rr["p"]}')
for ax,title in zip(axs,['Stretched exponentials','Representative Laurent tails']):
    ax.set_facecolor(paper);ax.axvline(10,c=grey,ls=':',lw=.8);ax.axhline(np.exp(-1),c=grey,ls=':',lw=.8)
    ax.set(xlim=(0,75),ylim=(1e-4,1.05),xlabel='physical time t',ylabel='k/k₀');ax.set_title(title,fontsize=10);ax.legend(frameon=False,fontsize=8)
save(fig,'models')
# Numeric checks: determinants, exact benchmark c, singular values, geometry.
# The oriented unit stopping input has physical endpoint +1/C (omega0=1).
stop_unit=np.array([c[1],-c[0]])/C
q_stop,v_stop=phys(end)@stop_unit
checks={
 'stop_endpoint_expected':float(1/C),
 'stop_endpoint_at_t_end':float(q_stop),
 'stop_endpoint_abs_error':float(abs(q_stop-1/C)),
 'stop_velocity_at_t_end':float(v_stop),
 'max_relative_dilated_det_error':float(np.max(abs(np.linalg.det(np.moveaxis(M,2,0))/omega(t)-1))),
 'max_physical_det_error':float(np.max(abs(np.linalg.det(np.moveaxis(phys(t),2,0))-1))),
 'max_axis_product_relative_error':float(np.max(abs(svals[:,0]*svals[:,1]/omega(t)-1))),
 'terminal_coefficients_exact_exponential':c.tolist(),
 'terminal_coefficients_numeric':M[1,:,-1].tolist(),
 'max_terminal_coefficient_error':float(np.max(abs(M[1,:,-1]-c))),
 'max_terminal_X_row':float(np.linalg.norm(M[0,:,-1])),
 'terminal_half_length':float(C),
 'stop_pair_residual':float(max(abs(terminal[0]),abs(terminal[6]))),
 'max_major_axis_increase':float(np.max(np.diff(svals[:,0]))),
 'max_minor_axis_increase':float(np.max(np.diff(svals[:,1])))
}
assert checks['max_physical_det_error']<1e-7
assert checks['max_axis_product_relative_error']<1e-7
assert checks['max_terminal_coefficient_error']<1e-7
assert checks['stop_pair_residual']<1e-10
assert checks['stop_endpoint_abs_error']<1e-6
assert abs(checks['stop_velocity_at_t_end'])<1e-8
( HERE/'numeric_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2))
# P7: a pair of orthogonal initial states gives the exact first moment.
# Compute both energies independently of SVD and recover extremes via the determinant law.
mean=np.sum(M*M,axis=(0,1))/2
ead=omega(t)
ep=mean+np.sqrt(np.maximum(0,mean**2-ead**2))
em=ead**2/ep
reconstructed=np.vstack([np.sqrt(ep),np.sqrt(em)])
mask=t<=135
err=float(np.max(np.abs(reconstructed[:,mask]-svals[mask].T)))
assert err<2e-6,err
fig=base_fig(7.2,2.85); axs=fig.subplots(1,3,gridspec_kw={'width_ratios':[1,1,2.3]})
fig.subplots_adjust(left=.04,right=.98,bottom=.20,top=.87,wspace=.38)
for ax,mat,title in zip(axs[:2],[np.eye(2),dil(16)],['Two starts','Same two starts, later']):
    ax.set_facecolor(paper); ax.axhline(0,color=grey,lw=.65); ax.axvline(0,color=grey,lw=.65)
    ax.spines[['left','bottom']].set_visible(False); ax.set_aspect('equal'); ax.set(xlim=(-1.16,1.16),ylim=(-1.16,1.16),xlabel='X',ylabel='v')
    ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title,fontsize=9)
    pts=mat@circle;ax.fill(*pts,color=blue,alpha=.11);ax.plot(*pts,color=ink,lw=1.3)
    for i,col in enumerate([blue,rust]):
        u=mat[:,i]
        ax.annotate('',xy=u,xytext=(0,0),arrowprops=dict(arrowstyle='->',lw=2,color=col,shrinkB=0));ax.scatter(*u,c=col,s=19,zorder=3)
        if title=='Two starts':
            ax.text(u[0]-.23 if i==0 else .10,u[1]+.02 if i==1 else .12,'1' if i==0 else '2',color=col,weight='bold',fontsize=9)
    if title=='Same two starts, later':
        ax.text(.04,.03,'E₁, E₂',transform=ax.transAxes,color=ink,fontsize=8)
ax=axs[2]; ax.set_facecolor(paper)
ax.semilogy(t[mask],svals[mask,0],color=blue,lw=2,label='long L')
ax.semilogy(t[mask],svals[mask,1],color=rust,lw=2,label='short S')
idx=np.flatnonzero(mask)[::200]
ax.scatter(t[idx],reconstructed[0,idx],s=18,facecolors=paper,edgecolors=blue,zorder=4)
ax.scatter(t[idx],reconstructed[1,idx],s=18,facecolors=paper,edgecolors=rust,zorder=4)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([0],[0],color=blue,lw=2,label='long L'),Line2D([0],[0],color=rust,lw=2,label='short S'),Line2D([0],[0],marker='o',markersize=4,linestyle='None',markerfacecolor=paper,markeredgecolor=ink,label='two-energy reconstruction')],loc='lower left',fontsize=7.2,frameon=False)
ax.set(xlim=(0,135),ylim=(1e-5,1.3),xlabel='physical time t',ylabel='principal radius')
ax.set_title('Reconstruct both axes',fontsize=10);ax.grid(axis='y',alpha=.2)
save(fig,'radius_reconstruction')
checks=json.loads((HERE/'numeric_checks.json').read_text());checks['max_radius_reconstruction_abs_error_t_le_135']=err;(HERE/'numeric_checks.json').write_text(json.dumps(checks,indent=2)+'\n')

# P9: the mismatch expansion, using the independent Astra benchmark.
ac=json.loads((HERE/'astra_checks.json').read_text())['benchmark']
fig=base_fig(7.2,2.65); ax1,ax2=fig.subplots(1,2)
fig.subplots_adjust(left=.10,right=.98,bottom=.21,top=.88,wspace=.34)
g0=ac['g']; step=ac['cell_width']; tt=np.linspace(0,24,361); knots=np.arange(0,24+step,step)
u=np.exp(g0*tt/2); ur=np.interp(tt,knots,np.exp(g0*knots/2))
ax1.plot(tt,u,c=ink,lw=1.6,label=r'true $u=\omega^{-1/2}$')
ax1.plot(tt,ur,c=gold,lw=1.5,ls='--',label='affine reference'); ax1.scatter(knots,np.exp(g0*knots/2),s=13,c=gold,zorder=3)
ax1.set(xlabel='time (normalized)',ylabel=r'$u$',title='Exact WKB on each cell');ax1.legend(frameon=False,fontsize=7.5)
rows=ac['rows'];orders=[r['order'] for r in rows]
ax2.semilogy(orders,[r['vector_error'] for r in rows],marker='o',c=blue,label='observed vector error',ms=3.5)
ax2.semilogy(orders,[r['analytic_bound'] for r in rows],marker='s',c=rust,ls='--',label='analytic bound',ms=3)
ax2.set(xlabel='highest correction order',ylabel='terminal coefficient error',title='Convergence toward both outputs',xticks=[0,2,4,6,8],ylim=(1e-15,1))
ax2.legend(frameon=False,fontsize=7.5);ax2.grid(axis='y',alpha=.25)
save(fig,'volterra')
