from pathlib import Path
# Reuse the actual LDraw mesh parser and part-rendering routine.
src=Path('render.py').read_text()
exec(src[:src.index('def config')])
from mathutils.bvhtree import BVHTree
from functools import lru_cache
rng=np.random.default_rng(1728)
tree=((1,(1,1)),((1,1),1))
def ry(a):
    t=math.radians(a);c,s=math.cos(t),math.sin(t)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def axis_frame(d):
    y=np.asarray(d)/np.linalg.norm(d)
    ref=np.array([0.,0.,1.]) if abs(y[2])<.9 else np.array([1.,0.,0.])
    x=np.cross(y,ref);x/=np.linalg.norm(x)
    z=np.cross(x,y)
    return np.column_stack((x,y,z))
I=np.eye(3)
# geometry of local bar tips as defined by the two LDraw meshes
tip1=np.array([30.,2,0]);d1=np.array([1.,0,0])
tip2=np.array([-10.0104,19.6673,0]);d2=np.array([-1.,1,0])/math.sqrt(2)
# Each record: part, color, orientation, translation, binary node path, role
def build(shape,angles,rolls,reinforced=False):
    records=[]; nodes=[]; terminal=[]
    def rec(t,A,b,path):
        n=len(nodes);nodes.append((path,b.copy()))
        Q=ry(180-angles[n])
        def add(part,color,R,x,role):
            records.append((part,color,A@R,A@x+b,path,role))
        add('32828',71,I,np.zeros(3),'straight')
        add('65578',72,Q,np.array([0.,8,0]),'angled')
        if reinforced: add('85861',14,I,np.array([0.,-8,0]),'extension')
        for j,(child,tip,d) in enumerate([(t[0],tip1,d1),(t[1],np.array([0.,8,0])+Q@tip2,Q@d2)]):
            if child==1:
                R=axis_frame(-d)
                add('85861',71,R,tip,'cap'+str(j))
                add('98138',4,R,tip+8*d,'tile'+str(j))
                terminal.append(A@(tip+8*d)+b)
            else:
                # +Y of child points out along parent's male bar; twist about that axis.
                R=axis_frame(d)@ry(rolls[len(nodes)-1])
                # If a collar is fitted, align its top face to the tip; the underlying node is another plate height away.
                rec(child,A@R,A@(tip+(8*d if reinforced else 0))+b,path+str(j))
    rec(shape,I,np.zeros(3),'')
    return records,np.array([p for _,p in nodes]),np.array(terminal)
# Search for visual spread and low approximate inter-part interference.
@lru_cache(None)
def localmesh(part):
    faces=[];vs=[];ids={}
    for face in polys(part+'.dat'):
        q=[]
        for v in face:
            k=tuple(round(float(a),4) for a in v)
            if k not in ids:ids[k]=len(vs);vs.append(k)
            q.append(ids[k])
        if len(set(q))>=3:faces.append(q)
    return np.array(vs),faces
def bvh(record):
    p,c,A,b,path,role=record
    v,f=localmesh(p)
    return BVHTree.FromPolygons([Vector(x) for x in (v@A.T+b)],f,all_triangles=False,epsilon=0.0001)
def check(records):
    trees=[bvh(r) for r in records]
    hits=[]
    for i,r in enumerate(records):
        for j,s in enumerate(records[:i]):
            if r[4]==s[4]:continue
            # Exempt parent bar and child main socket: designed contact pair.
            a,b=r,s
            if len(a[4])<len(b[4]):a,b=b,a
            if len(a[4])==len(b[4])+1 and a[4][:-1]==b[4] and a[5] in ('straight','extension') and b[5]==('straight' if a[4][-1]=='0' else 'angled'):continue
            overlaps=trees[i].overlap(trees[j])
            if overlaps:hits.append((r[4],r[5],s[4],s[5],len(overlaps)))
    return hits
# approximate part centers for screening, not used as exact physics
centers={p:localmesh(p)[0].mean(axis=0) for p in ['32828','65578','85861','98138']}
candidates=[]
for k in range(1600):
    angles=rng.uniform(41,77,5);rolls=rng.uniform(0,360,4)
    records,nodes,ends=build(tree,angles,rolls)
    pts=np.array([r[2]@centers[r[0]]+r[3] for r in records])
    D=np.linalg.norm(pts[:,None,:]-pts[None,:,:],axis=2)
    mask=np.triu(np.array([[a[4]!=b[4] for b in records] for a in records]),1)
    # avoid close centers of separate units; improve dispersion of terminal branches
    pen=np.sum(np.maximum(0,14-D[mask])**2)
    dd=np.linalg.norm(ends[:,None,:]-ends[None,:,:],axis=2)
    sep=np.min(dd[np.triu_indices(len(ends),1)])
    vals=np.linalg.svd(ends-ends.mean(axis=0),compute_uv=False)
    score=pen - 3*sep - .3*sum(vals)
    candidates.append((score,angles,rolls))
best=None
for _,ang,rol in sorted(candidates,key=lambda c:c[0])[:100]:
    records,nodes,ends=build(tree,ang,rol)
    hits=check(records)
    key=(len(hits),sum(h[-1] for h in hits),_)
    if best is None or key<best[0]:best=(key,ang,rol,records,nodes,ends,hits)
    if not hits:break
key,angles,rolls,records,nodes,ends,hits=best
print('SELECTED',key,'angles',angles,'rolls',rolls,'hits',hits,flush=True)
# Export editable part geometry references; include test collar in separate submodel.
def ldrawline(part,color,A,b):
    return '1 '+str(color)+' '+' '.join(f'{n:.7g}' for n in [*b,*A.flatten()])+' '+part+'.dat\n'
def simple(extra=False):
    a=55;Q=ry(180-a)
    p=[('32828',71,I,np.zeros(3),'','straight'),('65578',72,Q,np.array([0.,8,0]),'','angled')]
    if extra:p.append(('85861',14,I,np.array([0.,-8,0]),'','extension'))
    return p
with open('Typogeometries_Sculpture.mpd','w') as f:
    f.write('0 FILE Sculpture.ldr\n0 Ordered binary tree ((1,(1,1)),((1,1),1))\n0 !HISTORY 2026-12-24 Prototype; rotations and clearances require physical verification\n')
    for r in records:f.write(ldrawline(*r[:4]))
    f.write('0 NOFILE\n0 FILE Collar_Test.ldr\n0 Optional 85861 top collar (yellow)\n')
    for r in simple(True):f.write(ldrawline(*r[:4]))
    f.write('0 NOFILE\n')
# setup Blender scene using reuse of renderer helpers
exec(src[src.index('bpy.ops.object.select_all'):src.index('for idx,(name,lab')])
mats[14]=mat('Yellow collar',(.8,.52,.04))
# Clear labels and camera setup from old renderer; use neutral background, bright but not blown.
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.45,.45,.45,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.8
scene.cycles.samples=48
scene.render.resolution_x=1700;scene.render.resolution_y=1150
# Select camera view maximizing pairwise projected terminal separation and showing root direction.
candidates_view=[]
for z in np.linspace(.2,.9,6):
    for a in np.linspace(0,2*math.pi,50,endpoint=False):
        v=np.array([math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z])
        # view in Blender coordinates
        pv=np.array([blenderpoint(x) for x in ends]);pn=np.array([blenderpoint(x) for x in nodes])
        pp=np.vstack([pv,pn]);pr=pp-((pp@v)[:,None]*v)
        ds=np.linalg.norm(pr[:,None,:]-pr[None,:,:],axis=2)
        val=min(ds[np.triu_indices(len(pp),1)])+0.1*np.mean(ds)
        candidates_view.append((val,v))
_,v=max(candidates_view,key=lambda l:l[0])
view=Vector(v);forward=-view;right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward).normalized()
# Position model with all projected vertices centered.
verts=[]
for p,c,A,b,_,_ in records:
    v,f=localmesh(p)
    verts.extend([blenderpoint(x) for x in v@A.T+b])
bounds=[(min(q.dot(u) for q in verts),max(q.dot(u) for q in verts)) for u in (right,up,view)]
center=sum((u*((a+b)/2) for u,(a,b) in zip((right,up,view),bounds)),Vector((0,0,0)))
for p,c,A,b,_,_ in records:objpart(p,c,A,b,-center)
camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);scene.collection.objects.link(cam);cam.location=view*300;cam.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();camd.type='ORTHO';camd.ortho_scale=max((bounds[0][1]-bounds[0][0])*1.22,(bounds[1][1]-bounds[1][0])*1.22*1700/1150);scene.camera=cam
for name,pos,power,size in [('Key',view*130+up*110-right*70,150000,110),('Fill',view*110+right*120,90000,120),('Rim',-view*80+up*120,120000,120)]:
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
scene.view_settings.view_transform='AgX'
scene.render.filepath=str(out/'Typogeometries_Sculpture.png')
bpy.ops.render.render(write_still=True)
# Render comparison of open acute node with optional collar. View toward front root.
for o in list(scene.objects):
    if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
view=Vector((-.22,1.05,1.7)).normalized();forward=-view;right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward).normalized()
for i,extra in enumerate((False,True)):
    offset=right*(-38 if i==0 else 38)+up*8
    for p,c,A,b,_,_ in simple(extra):objpart(p,c,A,b,offset)
    label('Standard' if not extra else 'Extra hollow plate',offset-up*32,5)
cam.location=view*300;cam.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();camd.ortho_scale=145
scene.render.resolution_x=1500;scene.render.resolution_y=800
scene.render.filepath=str(out/'Typogeometries_Collar.png')
bpy.ops.render.render(write_still=True)
