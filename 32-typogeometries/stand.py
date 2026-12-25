from pathlib import Path
# Reuse the validated recursive assembly, parser and mesh-intersection routines.
s=Path('aggregate.py').read_text()
prefix=s[:s.index('# approximate part centers')]
prefix=prefix.replace("add('85861',71,R,tip,'cap'+str(j))","add('32607',2,R@ry(55*(n+j)),tip,'cap'+str(j))")
exec(prefix)
base=[]
# 3 plates, studs centered at x=+/-10 and 8 LDU between plate top faces.
for i in range(3):base.append(('35480',72,I,np.array([0.,8*i,0]),'base','plate'+str(i)))
for x in (-10,10):base.append(('48729b',71,ry(90),np.array([x,-12.,0]),'base','claw'))
T=np.array([[0,0,1],[0,-1,0],[1,0,0]],dtype=float)
base.append(('4697b',0,T,np.array([0.,-12,0]),'base','T-bar'))
rootR=np.diag([1.,-1.,-1.])
rootB=np.array([0.,-40,0])
def mounted(shape,angles,rolls,yaw):
    records,nodes,ends=build(shape,angles,rolls,True)
    A=ry(yaw)@rootR
    return [(p,c,A@R,A@b+rootB,path,role) for p,c,R,b,path,role in records], nodes@A.T+rootB,ends@A.T+rootB
# score potential poses for clearance and approximate balance; not a structural simulation.
parts=['32828','65578','85861','32607','98138','35480','48729b','4697b']
centers={p:localmesh(p)[0].mean(axis=0) for p in parts}
mass={'32828':.17,'65578':.17,'85861':.11,'32607':.23,'98138':.11,'35480':.27,'48729b':.2,'4697b':.15}
basepts=np.array([r[2]@centers[r[0]]+r[3] for r in base])
candidates=[]
for k in range(2500):
    angles=rng.uniform(45,77,5);rolls=rng.uniform(0,360,4);yaw=rng.uniform(0,360)
    records,nodes,ends=mounted(tree,angles,rolls,yaw)
    pts=np.array([r[2]@centers[r[0]]+r[3] for r in records])
    D=np.linalg.norm(pts[:,None,:]-pts[None,:,:],axis=2)
    mask=np.triu(np.array([[a[4]!=b[4] for b in records] for a in records]),1)
    pen=np.sum(np.maximum(0,14-D[mask])**2)
    # extra clearance for leaf foliage
    for i,r in enumerate(records):
        if r[0]=='32607':
            pen+=np.sum(np.maximum(0,16-D[i,np.array([a[4]!=r[4] for a in records])])**2)*.5
    sep=np.min(np.linalg.norm(ends[:,None,:]-ends[None,:,:],axis=2)[np.triu_indices(len(ends),1)])
    weights=np.array([mass[r[0]] for r in records+base])
    cm=np.average(np.vstack((pts,basepts)),axis=0,weights=weights)
    # positions lower than the base or too near base are undesirable; penalize sideways COM.
    low=np.maximum(0,pts[:,1]+5)
    score=pen+3*np.sum(low**2)+1.5*cm[0]**2+3.5*cm[2]**2-2.5*sep
    candidates.append((score,angles,rolls,yaw,cm))
best=None
for score,ang,rol,yaw,cm in sorted(candidates,key=lambda c:c[0])[:160]:
    records,nodes,ends=mounted(tree,ang,rol,yaw)
    hits=check(records)
    # verify stand-tree intersection; exempt the intended T-bar/root collar contact pair.
    trs=[bvh(r) for r in records];bs=[bvh(r) for r in base]
    for i,r in enumerate(records):
        for j,b in enumerate(base):
            if r[4]=='' and r[5]=='extension' and b[5]=='T-bar':continue
            ov=trs[i].overlap(bs[j])
            if ov:hits.append((r[4],r[5],'base',b[5],len(ov)))
    key=(len(hits),sum(h[-1] for h in hits),score)
    if best is None or key<best[0]:best=(key,ang,rol,yaw,records,nodes,ends,hits,cm)
    if not hits:break
key,angles,rolls,yaw,records,nodes,ends,hits,cm=best
print('SELECTED',key,'angles',angles,'rolls',rolls,'yaw',yaw,'hits',hits,'estimated COM',cm,flush=True)
allparts=base+records
def ldrawline(r):
    part,color,A,b,*_=r
    return '1 '+str(color)+' '+' '.join(f'{n:.7g}' for n in [*b,*A.flatten()])+' '+part+'.dat\n'
with open('Typogeometries_Botanical.mpd','w') as f:
    f.write('0 FILE Botanical_Tree.ldr\n0 Mounted ordered binary tree ((1,(1,1)),((1,1),1))\n0 !HISTORY 2026-12-24 Experimental mount and collars; physical fit untested\n')
    for r in allparts:f.write(ldrawline(r))
    f.write('0 NOFILE\n0 FILE Stand.ldr\n0 Three rounded open-stud plates, two claws, one T-bar\n')
    for r in base:f.write(ldrawline(r))
    f.write('0 NOFILE\n')
# use previous CAD renderer, build material palette
exec(src[src.index('bpy.ops.object.select_all'):src.index('for idx,(name,lab')])
mats[14]=mat('Yellow collars',(.8,.52,.04));mats[2]=mat('Green foliage',(.04,.32,.075));mats[0]=mat('Black T-bar',(.035,.04,.045))
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.5,.5,.5,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.8
scene.cycles.samples=48
scene.render.resolution_x=1700;scene.render.resolution_y=1450
# choose a mostly horizontal angle for the sculpture on its upright stand; reward clear branch endpoints and view of base crossbar.
pv=np.array([blenderpoint(x) for x in ends]);pn=np.array([blenderpoint(x) for x in nodes])
views=[]
for z in (.22,.34,.46):
    for a in np.linspace(0,2*math.pi,80,endpoint=False):
        v=np.array([math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z])
        pp=np.vstack([pv,pn]);pr=pp-((pp@v)[:,None]*v)
        ds=np.linalg.norm(pr[:,None,:]-pr[None,:,:],axis=2)
        val=min(ds[np.triu_indices(len(pp),1)])+.12*np.mean(ds)+8*abs(v[1])
        views.append((val,v))
_,v=max(views,key=lambda l:l[0]);view=Vector(v);forward=-view;right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward).normalized()
verts=[]
for p,c,A,b,_,_ in allparts:
    v,f=localmesh(p);verts.extend([blenderpoint(x) for x in v@A.T+b])
bounds=[(min(q.dot(u) for q in verts),max(q.dot(u) for q in verts)) for u in (right,up,view)]
center=sum((u*((a+b)/2) for u,(a,b) in zip((right,up,view),bounds)),Vector((0,0,0)))
for p,c,A,b,_,_ in allparts:objpart(p,c,A,b,-center)
camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);scene.collection.objects.link(cam);cam.location=view*300;cam.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();camd.type='ORTHO';camd.ortho_scale=max((bounds[0][1]-bounds[0][0])*1.2,(bounds[1][1]-bounds[1][0])*1.2*1700/1450);scene.camera=cam
for name,pos,power,size in [('Key',view*130+up*110-right*70,150000,110),('Fill',view*110+right*120,90000,120),('Rim',-view*80+up*120,120000,120)]:
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
scene.view_settings.view_transform='AgX'
scene.render.filepath=str(out/'Typogeometries_Botanical.png')
bpy.ops.render.render(write_still=True)
# detailed image of the stand showing one claw at each open-stud position
for o in list(scene.objects):
    if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
view=Vector((.45,1,.7)).normalized();forward=-view;right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward).normalized()
offset=Vector((0,0,-3))
for p,c,A,b,_,_ in base:objpart(p,c,A,b,offset)
cam.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();cam.location=view*200;camd.ortho_scale=90
scene.render.resolution_x=1000;scene.render.resolution_y=1000
scene.render.filepath=str(out/'Typogeometries_Stand.png')
bpy.ops.render.render(write_still=True)
