"""Retarget the cap/link/hub keyframes from the explicit symmetric roll law.
Run against the published Blend. Saves to a new file; does not alter the original.
"""
import bpy, numpy as np, math, json
from mathutils import Matrix, Vector
from pathlib import Path
O=np.array([0.,10,0]);ex,ey,ez=np.eye(3)
T=np.array([-10.0104,19.6673,0.])
d=np.array([-1.,1,0])/np.sqrt(2);w=np.array([1.,1,0])/np.sqrt(2)
src=np.column_stack((d,w,np.cross(d,w)))
a=6+(T+4*ey)@d;b=(T+4*ey)@w
model=json.loads(Path("coherent_model.json").read_text())
theta0=model["theta0_deg"];amplitude=model["amplitude_deg"];N=72;scale=.04
C=np.array([0.,0.,1.95])
def unit(v):return v/np.linalg.norm(v)
def part_pose(n,u):
 R=np.column_stack((-n,u,np.cross(-n,u)))@src.T
 t=O+6*n-R@T
 return [(t,R),(t-8*R[:,1],R)],t-4*R[:,1]
def pose(theta):
 co=(-a+math.sqrt((a*a+b*b)*(1-math.cos(math.radians(theta)))))/b
 si=math.sqrt(1-co*co)
 A,h1=part_pose(ex,co*ez+si*ey);B,h2=part_pose(ez,co*ex+si*ey)
 q=[(np.zeros(3),np.eye(3))]+A+B
 for n in (-ex,-ez):
  R=np.column_stack((ey,-n,np.cross(ey,-n)));q.append((O+18*n,R))
 X=unit(h2-h1); Z=-unit((h1+h2)/2-O);Y=np.cross(Z,X)
 rot=np.stack((X,Y,Z))
 return q,rot
obs=[bpy.data.objects[n] for n in ('Oxygen hub','Left angle link','H1','Right angle link','H2','Lone pair 1','Lone pair 2')]
for o in obs:o.animation_data_clear()
for frame in range(1,N+1):
 theta=theta0+amplitude*math.sin(2*math.pi*(frame-1)/N)
 q,rot=pose(theta)
 for ob,(t,R) in zip(obs,q):
  ob.location=Vector(C+scale*(rot@(t-O)))
  ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Matrix(rot@R).to_quaternion()
  ob.keyframe_insert(data_path='location',frame=frame)
  ob.keyframe_insert(data_path='rotation_quaternion',frame=frame)
for o in obs:
 for fc in o.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'Water_Bending_Rebuilt.blend'))
