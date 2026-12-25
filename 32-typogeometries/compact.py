from pathlib import Path
s=Path('stand.py').read_text()
exec(s[:s.index('# score potential poses')])
from scipy.spatial import ConvexHull
def rx(a):
    t=math.radians(a);c,s=math.cos(t),math.sin(t)
    return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
pivot=np.array([0.,-12.,0.])
def recolor(r):
    p,c,A,b,path,role=r
    c={'32828':70,'65578':308,'85861':84,'32607':2,'98138':4,'35480':25,'48729b':70,'4697b':308}[p]
    return p,c,A,b,path,role
def pose(angles,rolls,yaw,tilt):
    records,nodes,ends=mounted(tree,angles,rolls,yaw)
    R=rx(tilt)
    records=[recolor((p,c,R@A,R@(b-pivot)+pivot,path,role)) for p,c,A,b,path,role in records]
    stand=[recolor((p,c,R@A if role=='T-bar' else A,b,path,role)) for p,c,A,b,path,role in base]
    return records, nodes@R.T+pivot-pivot@R.T,ends@R.T+pivot-pivot@R.T,stand
parts=['32828','65578','85861','32607','98138','35480','48729b','4697b']
centers={p:localmesh(p)[0].mean(axis=0) for p in parts}
hullpts={p:localmesh(p)[0][ConvexHull(localmesh(p)[0]).vertices] for p in parts}
mass={'32828':.17,'65578':.17,'85861':.11,'32607':.23,'98138':.11,'35480':.27,'48729b':.2,'4697b':.15}
def hullvolume(records):
    pts=np.vstack([hullpts[r[0]]@r[2].T+r[3] for r in records])
    h=ConvexHull(pts)
    return h.volume,np.ptp(pts,axis=0)
# Compare same topology, same parts, to previously delivered configuration.
prev=[]
for line in Path('Typogeometries_Botanical.mpd').read_text().splitlines():
    if line=='0 NOFILE':break
    v=line.split()
    if v and v[0]=='1':
        p=v[-1].removesuffix('.dat')
        if p not in {'35480','48729b','4697b'}:
            n=np.array([float(vv) for vv in v[2:14]])
            prev.append((p,int(v[1]),n[3:].reshape(3,3),n[:3]))
V0,span0=hullvolume(prev);print('PREVIOUS hull',V0,'span',span0,flush=True)
def evaluate(ang,rol,yaw,tilt):
    records,nodes,ends,stand=pose(ang,rol,yaw,tilt)
    pts=np.array([r[2]@centers[r[0]]+r[3] for r in records])
    D=np.linalg.norm(pts[:,None,:]-pts[None,:,:],axis=2)
    mask=np.triu(np.array([[a[4]!=b[4] for b in records] for a in records]),1)
    pen=np.sum(np.maximum(0,14-D[mask])**2)
    for i,r in enumerate(records):
        if r[0]=='32607':pen+=1.0*np.sum(np.maximum(0,np.array([30 if a[0]=='32607' else 20 for a in records])-D[i])**2*np.array([a[4]!=r[4] for a in records]))
    basepts=np.array([r[2]@centers[r[0]]+r[3] for r in stand])
    weights=np.array([mass[r[0]] for r in records+stand])
    cm=np.average(np.vstack((pts,basepts)),axis=0,weights=weights)
    v,span=hullvolume(records)
    # Leaves should generally grow above the root. Penalize downward terminal ends and internal nodes.
    rise=nodes[0,1]-ends[:,1]
    rise_node=nodes[0,1]-nodes[1:,1]
    low=np.maximum(0,pts[:,1]+5)
    # Avoid flat planar growth: compactness through volume AND horizontal width, not mere flattening.
    hwidth=max(span[0],span[2]); aspect_min=min(span[0],span[2])/max(hwidth,1)
    score=(140*math.log(v/V0)+.65*hwidth+
           1.1*np.sum(np.maximum(0,12-rise)**2)+.6*np.sum(np.maximum(0,-rise_node)**2)
           -.55*np.mean(rise)+.65*pen+4*np.sum(low**2)+.5*cm[0]**2+1.4*cm[2]**2
           +55*max(0,.55-aspect_min)**2)
    return score,v,span,cm,rise,records,nodes,ends,stand
candidates=[]
for k in range(2500):
    ang=rng.uniform(38,76,5);rol=rng.uniform(0,360,4);yaw=rng.uniform(0,360);tilt=rng.uniform(-48,48)
    score,*_=evaluate(ang,rol,yaw,tilt)
    candidates.append((score,ang,rol,yaw,tilt))
# Refine the best seeds with small mutations, preserving tilt and acute-angle constraints.
for k in range(600):
    pool=sorted(candidates,key=lambda c:c[0])[:25]
    _,a,r,y,t=pool[int(rng.integers(len(pool)))]
    ang=np.clip(a+rng.normal(0,5,5),32,82);rol=(r+rng.normal(0,16,4))%360;yaw=(y+rng.normal(0,13))%360;tilt=float(np.clip(t+rng.normal(0,7),-48,48))
    score,*_=evaluate(ang,rol,yaw,tilt)
    candidates.append((score,ang,rol,yaw,tilt))
for tt in np.linspace(-48,48,49):
    ang=np.array([76.248609,66.26372673,64.36133572,63.3144236,71.94551809]);rol=np.array([158.04840867,280.84961642,173.99549687,86.40888828]);yaw=346.1646231910328;score,*_=evaluate(ang,rol,yaw,float(tt));candidates.append((score,ang,rol,yaw,float(tt)))
print('search candidates',len(candidates),flush=True)
best=None
for score,ang,rol,yaw,tilt in sorted(candidates,key=lambda c:c[0])[:520]:
    score,v,span,cm,rise,records,nodes,ends,stand=evaluate(ang,rol,yaw,tilt)
    hits=check(records)
    trs=[bvh(r) for r in records];bs=[bvh(r) for r in stand]
    for i,r in enumerate(records):
        for j,b in enumerate(stand):
            if r[4]=='' and r[5]=='extension' and b[5]=='T-bar':continue
            ov=trs[i].overlap(bs[j])
            if ov:hits.append((r[4],r[5],'base',b[5],len(ov)))
    key=(len(hits),sum(h[-1] for h in hits),score)
    if best is None or key<best[0]:best=(key,v,span,cm,rise,records,nodes,ends,stand,hits,ang,rol,yaw,tilt)
    if not hits:break
key,v,span,cm,rise,records,nodes,ends,stand,hits,ang,rol,yaw,tilt=best
print('SELECTED',key,'hull',v,'span',span,'relative',v/V0,'root tilt',tilt,'leaf rise',rise,'COM',cm,'hits',hits,flush=True)
allparts=stand+records
# Export newly named model, leave original unchanged.
s=Path('stand.py').read_text();exec(s[s.index('def ldrawline'):s.index('# use previous CAD renderer')].replace('Typogeometries_Botanical.mpd','Typogeometries_Bonsai.mpd').replace(' in base:', ' in stand:'))
# Render the sculpture in revised colours, with the original geometry.
exec(src[src.index('bpy.ops.object.select_all'):src.index('for idx,(name,lab')])
mats[70]=mat('Reddish brown',(.24,.085,.035));mats[308]=mat('Dark brown',(.115,.037,.017));mats[84]=mat('Medium nougat',(.55,.27,.12));mats[25]=mat('Orange pot',(.9,.25,.025));mats[2]=mat('Green foliage',(.035,.30,.07))
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.66,.65,.61,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
scene.cycles.samples=64
scene.render.resolution_x=1500;scene.render.resolution_y=1500
# camera views chosen based on clear terminals plus base visibility
pv=np.array([blenderpoint(x) for x in ends]);pn=np.array([blenderpoint(x) for x in nodes])
views=[]
for z in (.13,.25,.35):
    for a in np.linspace(0,2*math.pi,100,endpoint=False):
        vv=np.array([math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z])
        pp=np.vstack([pv,pn]);pr=pp-((pp@vv)[:,None]*vv)
        ds=np.linalg.norm(pr[:,None,:]-pr[None,:,:],axis=2)
        val=min(ds[np.triu_indices(len(pp),1)])+.09*np.mean(ds)+6*abs(vv[1])
        views.append((val,vv))
_,vv=max(views,key=lambda l:l[0]);view=Vector(vv);forward=-view;right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward).normalized()
verts=[]
for p,c,A,b,_,_ in allparts:
    verts.extend([blenderpoint(x) for x in localmesh(p)[0]@A.T+b])
bounds=[(min(q.dot(u) for q in verts),max(q.dot(u) for q in verts)) for u in (right,up,view)]
center=sum((u*((a+b)/2) for u,(a,b) in zip((right,up,view),bounds)),Vector((0,0,0)))
for p,c,A,b,_,_ in allparts:objpart(p,c,A,b,-center)
camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);scene.collection.objects.link(cam);cam.location=view*300;cam.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();camd.type='ORTHO';camd.ortho_scale=max((bounds[0][1]-bounds[0][0])*1.24,(bounds[1][1]-bounds[1][0])*1.24);scene.camera=cam
# use ground plane, natural warm background and subtle shadows
floorz=min(q.z for q in verts)-center.z-.05
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,floorz));floor=bpy.context.object;floor.data.materials.append(mat('Warm neutral backdrop',(.6,.56,.49)))
for name,pos,power,size in [('Key',view*130+up*130-right*70,190000,110),('Fill',view*110+right*120,85000,120),('Rim',-view*80+up*120,100000,120)]:
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
scene.view_settings.view_transform='AgX'
scene.render.filepath=str(out/'Typogeometries_Bonsai.png')
bpy.ops.render.render(write_still=True)
