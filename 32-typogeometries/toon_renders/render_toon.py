import json, os, sys, math, time
from pathlib import Path
import bpy,bmesh
from mathutils import Matrix, Vector
import numpy as np
base=Path.cwd()/'toon_renders'
data=json.loads((base/'manifest.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.film_transparent=True
s.display.render_aa='16'
shade=s.display.shading
shade.light='STUDIO'
print('STUDIO LIGHTS', [(i.name,i.type) for i in bpy.context.preferences.studio_lights],flush=True)
shade.studio_light='paint.sl'
shade.color_type='MATERIAL'
shade.show_shadows=True
shade.show_specular_highlight=True
shade.show_cavity=True
shade.cavity_type='BOTH'
shade.cavity_ridge_factor=1.1;shade.cavity_valley_factor=0.8
shade.curvature_ridge_factor=0.75;shade.curvature_valley_factor=0.75
shade.show_object_outline=True
shade.object_outline_color=(0.12,0.065,0.045)
s.view_settings.view_transform='Standard'
s.view_settings.look='None';s.view_settings.exposure=0.7
camdat=bpy.data.cameras.new('Orthographic')
cam=bpy.data.objects.new('camera',camdat);s.collection.objects.link(cam);s.camera=cam
camdat.type='ORTHO';camdat.sensor_fit='HORIZONTAL';camdat.clip_end=20000;cam.location=(0,0,5000)
def srgb(c):
 c=c/255
 return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
materials={}
for cc,hx in data['palette'].items():
 m=bpy.data.materials.new(cc)
 rgb=[srgb(int(hx[i:i+2],16)) for i in (1,3,5)]
 m.diffuse_color=(*rgb,1)
 materials[int(cc)]=m
meshes={}
def getmesh(p,co):
 key=(p,co)
 if key in meshes:return meshes[key]
 verts=[];faces=[];seen={}
 for f in data['meshes'][p]:
  face=[]
  for v in f:
   k=tuple(round(float(q),4) for q in v)
   if k not in seen:seen[k]=len(verts);verts.append(k)
   face.append(seen[k])
  # collapse duplicate indices in degenerate polygon
  face=list(dict.fromkeys(face))
  if len(face)>=3:faces.append(face)
 me=bpy.data.meshes.new(p+'_'+str(co));me.from_pydata(verts,[],faces);me.validate(verbose=False);me.update()
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 for f in bm.faces:f.smooth=True
 for e in bm.edges:
  if e.is_manifold:
   try:e.smooth=e.calc_face_angle()<math.radians(43)
   except:e.smooth=False
  else:e.smooth=False
 bm.to_mesh(me);bm.free();me.update()
 me.materials.append(materials[co]);meshes[key]=me
 return me
jobs=list(data['jobs'].items())
if '--' in sys.argv:
 arg=sys.argv[sys.argv.index('--')+1:]
 if arg and arg[0]=='test':
  jobs=[max(jobs,key=lambda kv:len(kv[1]['items']))]
for i,(key,j) in enumerate(jobs):
 dest=base/(key+'.png')
 if dest.exists():continue
 for o in list(s.objects):
  if o!=cam:bpy.data.objects.remove(o,do_unlink=True)
 B=Matrix(j['basis']);sc=j['scale'];mid=j['mid']
 for p,co,A,b in j['items']:
  me=getmesh(p,co);o=bpy.data.objects.new(p,me);s.collection.objects.link(o)
  T=(B@Matrix(A))*sc;loc=(B@Vector(b))*sc;loc.x-=mid[0]*sc;loc.y-=mid[1]*sc
  M=T.to_4x4();M.translation=loc;o.matrix_world=M
 w,h=j['w'],j['h']
 camdat.ortho_scale=w
 # Maintain exact aspect, render enough pixels to keep printed lines clean
 fac=3.0
 s.render.resolution_x=max(16,round(w*fac));s.render.resolution_y=max(16,round(h*fac))
 s.render.filepath=str(dest)
 print(f'RENDER {i+1}/{len(jobs)} {key} {w}x{h}',flush=True)
 bpy.ops.render.render(write_still=True)
