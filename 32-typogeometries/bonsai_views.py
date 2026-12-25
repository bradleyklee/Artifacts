from pathlib import Path
import sys
src=Path('render.py').read_text()
exec(src[:src.index('def config')])
exec(src[src.index('bpy.ops.object.select_all'):src.index('for idx,(name,lab')])
mats[70]=mat('Reddish brown',(.24,.085,.035));mats[308]=mat('Dark brown',(.115,.037,.017));mats[84]=mat('Medium nougat',(.55,.27,.12));mats[25]=mat('Orange pot',(.9,.25,.025));mats[2]=mat('Green foliage',(.035,.30,.07))
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.66,.65,.61,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
scene.cycles.use_denoising=False
allparts=[]
for line in Path('Typogeometries_Bonsai.mpd').read_text().splitlines():
    if line=='0 NOFILE':break
    v=line.split()
    if not v or v[0]!='1':continue
    n=np.array([float(x) for x in v[2:14]])
    allparts.append((v[-1].removesuffix('.dat'),int(v[1]),n[3:].reshape(3,3),n[:3]))
for p,c,A,b in allparts:objpart(p,c,A,b,Vector((0,0,0)))
verts=[o.matrix_world @ v.co for o in scene.objects if o.type=='MESH' for v in o.data.vertices]
camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);scene.collection.objects.link(cam);camd.type='ORTHO';scene.camera=cam
floorz=min(q.z for q in verts)-.05
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,floorz));floor=bpy.context.object;floor.data.materials.append(mat('Warm neutral backdrop',(.6,.56,.49)))
lights=[]
for name,power,size in [('Key',190000,110),('Fill',85000,120),('Rim',100000,120)]:
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);lights.append(o)
scene.view_settings.view_transform='AgX'
def render(a,e,path,size,samples):
    a,e=map(math.radians,(a,e));view=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));forward=-view;right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward).normalized()
    bounds=[(min(q.dot(u) for q in verts),max(q.dot(u) for q in verts)) for u in (right,up,view)]
    center=sum((u*((a+b)/2) for u,(a,b) in zip((right,up,view),bounds)),Vector((0,0,0)))
    cam.location=center+view*300;cam.rotation_euler=forward.to_track_quat('-Z','Y').to_euler()
    camd.ortho_scale=max((bounds[0][1]-bounds[0][0])*1.16,(bounds[1][1]-bounds[1][0])*1.16)
    for o,pos in zip(lights,[view*130+up*130-right*70,view*110+right*120,-view*80+up*120]):
        o.location=center+pos;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
    scene.cycles.samples=samples
    scene.render.resolution_x=size;scene.render.resolution_y=size
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args:
    render(float(args[0]),float(args[1]),Path(args[2]),int(args[3]),int(args[4]))
else:
    for a in range(0,360,45):render(a,23,Path('/tmp')/f'bv{a}.png',320,8)
