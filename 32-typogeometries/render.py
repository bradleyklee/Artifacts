from pathlib import Path
import bpy, math, numpy as np
from mathutils import Vector
root=Path.cwd()/ 'ldraw'
out=Path.cwd()
def locate(name):
    name=name.replace('\\','/').lower()
    for d in ['parts','p']:
        q=root/d/name
        if q.exists():return q
    raise FileNotFoundError(name)
def polys(name, A=None, b=None, flip=False):
    A=np.eye(3) if A is None else A; b=np.zeros(3) if b is None else b
    result=[]; inv=False; cw=False
    for line in locate(name).read_text(errors='replace').splitlines():
        l=line.split()
        if not l:continue
        if l[0]=='0':
            if 'BFC' in l:
                if 'CW' in l:cw=True
                if 'CCW' in l:cw=False
                if 'INVERTNEXT' in l:inv=True
        elif l[0]=='1':
            v=np.array([float(x) for x in l[2:14]])
            mat=v[3:].reshape((3,3))
            result.extend(polys(' '.join(l[14:]),A@mat,A@v[:3]+b,flip^inv))
            inv=False
        elif l[0] in ('3','4'):
            v=np.array([float(x) for x in l[2:]]).reshape((-1,3))
            arr=[A@x+b for x in v]
            if flip^cw^(np.linalg.det(A)<0):arr.reverse()
            result.append(arr)
    return result
def rot(theta):
    t=math.radians(theta); c=math.cos(t);s=math.sin(t)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
I=np.eye(3)
def config(l,r):
    p=[('32828',71,I,np.zeros(3)),('65578',72,I,np.array([0,8,0]))]
    for yes,tip,R in [(l,[30,2,0],rot(90)),(r,[-10.0104,27.6673,0],rot(-135))]:
        if yes:
            x=np.array(tip)
            p += [('85861',71,R,x),('98138',4,R,x+R@np.array([0,-8,0]))]
    return p
variants=[('Spades','(1,1)',True,True),('Clubs','(+,+)',False,False),('Hearts','(1,+)',True,False),('Diamonds','(+,1)',False,True)]
# LDraw model file, separate named submodels selectable in Studio
with open(out/'Typogeometries.mpd','w') as f:
    for name,lab,l,r in variants:
        f.write(f'0 FILE {name}.ldr\n0 Typogeometries {lab}\n0 Name: {name}.ldr\n0 Author: Brad Klee\n')
        for part,color,R,x in config(l,r):
            f.write('1 '+str(color)+' '+' '.join(f'{n:.6g}' for n in list(x)+list(R.flatten()))+' '+part+'.dat\n')
        f.write('0 NOFILE\n')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=64; scene.cycles.use_denoising=False
scene.render.resolution_x=1600;scene.render.resolution_y=1160;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.23,.23,.23,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.7
def mat(name,c):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.25
    return m
mats={71:mat('Light bluish gray',(.52,.55,.58)),72:mat('Dark bluish gray',(.19,.21,.24)),4:mat('Red',(.62,.025,.025))}
labelmat=mat('Ink',(.75,.78,.85))
def blenderpoint(p):return Vector((p[0],p[2],-p[1]))
# camera sees x-positive to left
view=Vector((0,1.25,1.15)).normalized(); forward=-view
right=forward.cross(Vector((0,0,1))).normalized(); up=right.cross(forward).normalized()
def objpart(part,color,R,x,offset):
    fs=polys(part+'.dat',R,x)
    vertices=[];faces=[];idx={}
    for face in fs:
        f=[]
        for v in face:
            k=tuple(round(float(a),4) for a in v)
            if k not in idx:idx[k]=len(vertices);vertices.append(blenderpoint(k))
            f.append(idx[k])
        if len(set(f))>=3:faces.append(f)
    mesh=bpy.data.meshes.new(part);mesh.from_pydata(vertices,[],faces);mesh.update()
    o=bpy.data.objects.new(part,mesh);scene.collection.objects.link(o);o.location=offset;o.data.materials.append(mats[color])
    # Preserve mechanical edges, smooth cylindrical facets via angle split modifier.
    for p in mesh.polygons:p.use_smooth=True
    mod=o.modifiers.new('Sharp molded edges','EDGE_SPLIT');mod.split_angle=math.radians(35)
def label(s,pos,size):
    d=bpy.data.curves.new(s,'FONT');d.body=s;d.size=size;d.align_x='CENTER';d.align_y='CENTER';d.materials.append(labelmat)
    o=bpy.data.objects.new(s,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=view.to_track_quat('Z','Y').to_euler()
for idx,(name,lab,l,r) in enumerate(variants):
    px=(-52 if idx%2==0 else 52);py=(37 if idx<2 else -33)
    offset=right*px+up*py
    for part,color,R,x in config(l,r):objpart(part,color,R,x,offset)
    label(name+'  '+lab,offset-up*40,5.5)
# camera and lights
camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);scene.collection.objects.link(cam);cam.location=view*300+up*(-4);cam.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();camd.type='ORTHO';camd.ortho_scale=212;scene.camera=cam
for name,pos,power,size in [('Key',(-120,90,180),100000,160),('Fill',(100,80,60),55000,140),('Rim',(0,-100,120),85000,100)]:
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.render.filepath=str(out/'Typogeometries_CAD.png')
bpy.ops.render.render(write_still=True)
