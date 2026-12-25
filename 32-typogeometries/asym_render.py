from pathlib import Path
import json
src=Path('render.py').read_text()
exec(src[:src.index('def config')])
exec(src[src.index('bpy.ops.object.select_all'):src.index('for idx,(name,lab')])
mats[70]=mat('Reddish brown',(.24,.085,.035));mats[308]=mat('Dark brown',(.115,.037,.017));mats[84]=mat('Medium nougat',(.55,.27,.12));mats[25]=mat('Orange pot',(.9,.25,.025));mats[2]=mat('Green foliage',(.035,.30,.07))
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.66,.65,.61,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=650;scene.render.resolution_y=790;scene.view_settings.view_transform='AgX'
results=json.loads(Path('asym_results.json').read_text())
camd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camd);scene.collection.objects.link(cam);camd.type='ORTHO';scene.camera=cam
lights=[]
for name,power,size in [('Key',190000,110),('Fill',85000,120),('Rim',100000,120)]:
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);lights.append(o)
floorz=-24.05
bpy.ops.mesh.primitive_plane_add(size=20000,location=(0,0,floorz));floor=bpy.context.object;floor.data.materials.append(mat('Warm neutral backdrop',(.6,.56,.49)))
# uniform framing in world units; each model uses the same scale, base aligned.
scale=max(max(r['span'][1]+66, max(r['span'][0],r['span'][2])*790/650+20) for r in results)*1.10
for item in results:
    for o in list(scene.objects):
        if o.type=='MESH' and o!=floor:bpy.data.objects.remove(o,do_unlink=True)
    for ln in item['parts']:
        v=ln.split();n=np.array([float(x) for x in v[2:14]])
        objpart(v[-1][:-4],int(v[1]),n[3:].reshape(3,3),n[:3],Vector((0,0,0)))
    verts=[o.matrix_world @ v.co for o in scene.objects if o.type=='MESH' and o!=floor for v in o.data.vertices]
    a,e=map(math.radians,item['view']);view=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));forward=-view;right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward).normalized()
    bounds=[(min(q.dot(u) for q in verts),max(q.dot(u) for q in verts)) for u in (right,up,view)]
    center=right*((bounds[0][0]+bounds[0][1])/2)+up*(bounds[1][0]+scale*.43)+view*((bounds[2][0]+bounds[2][1])/2)
    cam.location=center+view*300;cam.rotation_euler=forward.to_track_quat('-Z','Y').to_euler();camd.ortho_scale=scale
    for o,pos in zip(lights,[view*130+up*130-right*70,view*110+right*120,-view*80+up*120]):
        o.location=center+pos;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=f'/tmp/asym_{item["label"]}.png';bpy.ops.render.render(write_still=True)
