"""Exact radius splitting for inverse-square stiffness, and a local-spectrum stress test."""
import json, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from scipy.special import jv
HERE=Path(__file__).resolve().parent
pal=json.loads((HERE/'figures.json').read_text())['palette']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':pal['ink'],'xtick.color':pal['ink'],'ytick.color':pal['ink'],'text.color':pal['ink'],'axes.edgecolor':pal['neutral'],'mathtext.fontset':'stix','figure.facecolor':pal['paper'],'axes.facecolor':pal['paper']})
fig,axs=plt.subplots(2,2,figsize=(10.5,7.3),layout='constrained')
for ax,eta,title in zip(axs.flat[:3], [0.8,2.,4.], ['Rotation-dominated','Critical generator','Squeeze-dominated']):
    tau=np.linspace(0,6,750)
    h2=eta**2/4-1
    s=np.sin(np.sqrt(-h2)*tau)/np.sqrt(-h2) if h2<0 else tau if h2==0 else np.sinh(np.sqrt(h2)*tau)/np.sqrt(h2)
    sigma=np.arcsinh(eta*np.abs(s)/2)
    area=np.exp(-eta*tau/2)
    ax.semilogy(tau,area*np.exp(sigma),color=pal['positive'],lw=2.5,label='long radius L')
    ax.semilogy(tau,area*np.exp(-sigma),color=pal['negative'],lw=2.5,label='short radius S')
    ax.semilogy(tau,area,color=pal['accent'],lw=1.8,ls='--',label='area radius')
    ax.set_title(title+f'  ($\\eta={eta:g}$)',loc='left',fontweight='bold')
    ax.set_xlabel('oscillation clock  τ')
    ax.set_ylabel('radius / initial radius')
    ax.set_ylim(1e-10,1.3)
    if eta<1:ax.set_ylim(0.04,1.3)
    if eta==2:ax.set_ylim(1e-5,1.3)
    ax.grid(alpha=.15,which='major')
axs[0,0].legend(loc='lower left',frameon=False,fontsize=9)
ax=axs[1,1]
g=np.geomspace(.001,.15,300); exact=np.hypot(jv(0,1/g),jv(1,1/g))
naive=np.sqrt(g/np.e)
ax.semilogx(g,naive/exact,color=pal['negative'],lw=2.5,label='local eigenvalue guess / exact')
ax.axhline(np.sqrt(np.pi/(2*np.e)),color=pal['accent'],ls='--',lw=1.7,label='slow-aging limit (0.760)')
ax.axhline(1,color=pal['positive'],lw=1,ls=':',label='exact')
ax.set_ylim(.72,1.015); ax.set_xlabel('exponential aging rate  $g/\\omega_0$');ax.set_ylabel('predicted / exact terminal radius')
ax.set_title('Exponential: local spectrum alone fails',loc='left',fontweight='bold');ax.grid(alpha=.15)
ax.legend(loc='center left',bbox_to_anchor=(0.02,0.68),frameon=False,fontsize=8.5)
fig.suptitle('Remove area contraction; solve the two radii',fontsize=22,fontweight='bold')
fig.savefig(HERE/'figures'/'matrix_radius.pdf',bbox_inches='tight')
fig.savefig(HERE/'figures'/'matrix_radius.png',dpi=180,bbox_inches='tight')
