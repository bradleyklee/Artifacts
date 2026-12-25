from pathlib import Path
s=Path('compact.py').read_text()
exec(s[:s.index('# Compare same topology')])
import json
shapes=[(1,(((1,1),1),(1,1))),(1,((1,1),((1,1),1))),(((1,(1,1)),(1,1)),1),(((1,1),(1,(1,1))),1)]
def expr(t):return '('+','.join(expr(q) for q in t)+')' if isinstance(t,tuple) else str(t)
def stats(records):
    vol,span=hullvolume(records)
    return vol,span
old=[]
for line in Path('Typogeometries_Bonsai.mpd').read_text().splitlines():
    if line=='0 NOFILE':break
    v=line.split()
    if v and v[0]=='1':
        p=v[-1].removesuffix('.dat')
        if p not in {'35480','48729b','4697b'}:
            n=np.array([float(vv) for vv in v[2:14]])
            old.append((p,int(v[1]),n[3:].reshape(3,3),n[:3]))
oldv,oldspan=stats(old)
print('BASELINE',oldv,oldspan,flush=True)
def evaluate(ang,rol,yaw,tilt):
    records,nodes,ends,stand=pose(ang,rol,yaw,tilt)
    pts=np.array([r[2]@centers[r[0]]+r[3] for r in records])
    D=np.linalg.norm(pts[:,None,:]-pts[None,:,:],axis=2)
    mask=np.triu(np.array([[a[4]!=b[4] for b in records] for a in records]),1)
    pen=np.sum(np.maximum(0,14-D[mask])**2)
    for i,r in enumerate(records):
        if r[0]=='32607':pen+=np.sum(np.maximum(0,np.array([28 if a[0]=='32607' else 17 for a in records])-D[i])**2*np.array([a[4]!=r[4] for a in records]))
    basepts=np.array([r[2]@centers[r[0]]+r[3] for r in stand])
    weights=np.array([mass[r[0]] for r in records+stand])
    cm=np.average(np.vstack((pts,basepts)),axis=0,weights=weights)
    v,span=hullvolume(records)
    rise=nodes[0,1]-ends[:,1]
    low=np.maximum(0,pts[:,1]+5)
    rise_node=nodes[0,1]-nodes[1:,1]
    hwidth=max(span[0],span[2]); narrow=min(span[0],span[2])/max(hwidth,1)
    # tall, compact and naturally cantilevered: reward elevation of the crown,
    # preserve some depth, penalize low joints, excess spread and imbalance.
    score=(47*math.log(v/oldv)+.48*hwidth-1.65*span[1]-.23*np.mean(rise)
      +1.1*np.sum(np.maximum(0,-6-rise)**2)+.55*np.sum(np.maximum(0,-rise_node)**2)
      +.65*pen+4*np.sum(low**2)+.32*cm[0]**2+.8*cm[2]**2+55*max(0,.43-narrow)**2)
    return score,v,span,cm,rise,records,nodes,ends,stand
def hits_test(records,stand):
    hits=check(records);trs=[bvh(r) for r in records];bs=[bvh(r) for r in stand]
    for i,r in enumerate(records):
        for j,b in enumerate(stand):
            if r[4]=='' and r[5]=='extension' and b[5]=='T-bar':continue
            ov=trs[i].overlap(bs[j])
            if ov:hits.append((r[4],r[5],'base',b[5],len(ov)))
    return hits
def line(r):
    p,c,A,b,*_=r
    return '1 '+str(c)+' '+' '.join(f'{x:.7g}' for x in [*b,*A.flatten()])+' '+p+'.dat\n'
results=[]
for idx,tree in enumerate(shapes):
    rng=np.random.default_rng(21890+idx)
    candidates=[]
    for k in range(2000):
        ang=rng.uniform(35,80,5);rol=rng.uniform(0,360,4);yaw=rng.uniform(0,360);tilt=rng.uniform(-48,48)
        score,*_=evaluate(ang,rol,yaw,tilt)
        candidates.append((score,ang,rol,yaw,tilt))
    for k in range(1000):
        pool=sorted(candidates,key=lambda c:c[0])[:35]
        _,a,r,y,t=pool[int(rng.integers(len(pool)))]
        ang=np.clip(a+rng.normal(0,6,5),32,83);rol=(r+rng.normal(0,15,4))%360;yaw=(y+rng.normal(0,14))%360;tilt=float(np.clip(t+rng.normal(0,8),-48,48))
        score,*_=evaluate(ang,rol,yaw,tilt);candidates.append((score,ang,rol,yaw,tilt))
    best=None
    for score,ang,rol,yaw,tilt in sorted(candidates,key=lambda c:c[0])[:350]:
        score,v,span,cm,rise,records,nodes,ends,stand=evaluate(ang,rol,yaw,tilt)
        hits=hits_test(records,stand)
        key=(len(hits),sum(h[-1] for h in hits),score)
        if best is None or key<best[0]:best=(key,v,span,cm,rise,records,nodes,ends,stand,hits,ang,rol,yaw,tilt)
        if not hits:break
    key,v,span,cm,rise,records,nodes,ends,stand,hits,ang,rol,yaw,tilt=best
    label='ABCD'[idx]
    print('SELECTED',label,expr(tree),key,'hull',v,'span',span,'tilt',tilt,'CM',cm,'rise',rise,'hits',hits,flush=True)
    allparts=stand+records
    # Select a view that shows the trunk/forks and terminal tips; reward side visibility of pot.
    P=np.vstack([nodes,ends]);ps=P[:,[0,2,1]].copy();ps[:,2]*=-1
    opts=[]
    for elevation in (12,19,27):
        for a in np.linspace(0,360,72,endpoint=False):
            z=math.sin(math.radians(elevation));aa=math.radians(a)
            vv=np.array([math.cos(aa)*math.sqrt(1-z*z),math.sin(aa)*math.sqrt(1-z*z),z])
            pr=ps-((ps@vv)[:,None]*vv)
            ds=np.linalg.norm(pr[:,None,:]-pr[None,:,:],axis=2)
            score=np.min(ds[np.triu_indices(len(ps),1)])+.12*np.mean(ds)+3*abs(vv[1])
            opts.append((score,a,elevation))
    _,az,el=max(opts)
    results.append(dict(label=label,tree=expr(tree),span=span.tolist(),volume=v,tilt=tilt,cm=cm.tolist(),rise=rise.tolist(),hits=hits,view=[az,el],parts=[line(r) for r in allparts]))
    Path('asym_results.json').write_text(json.dumps(results,indent=2))
# one model for viewing all four, with independently selectable submodels
with open('Typogeometries_Asymmetric_Bonsais.mpd','w') as f:
    f.write('0 FILE Comparison.ldr\n0 Four asymmetric bonsai studies with equal inventories\n')
    for i,r in enumerate(results):f.write(f'1 16 {i*215} 0 0 1 0 0 0 1 0 0 0 1 Bonsai_{r["label"]}.ldr\n')
    f.write('0 NOFILE\n')
    for r in results:
        f.write(f'0 FILE Bonsai_{r["label"]}.ldr\n0 {r["tree"]}\n0 Experimental geometry; physical fit not tested\n')
        f.writelines(r['parts']);f.write('0 NOFILE\n')
