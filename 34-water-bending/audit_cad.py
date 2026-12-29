import bpy, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import combinations
from pathlib import Path

model=json.loads(Path("coherent_model.json").read_text())
s=bpy.context.scene
names=['Oxygen hub','Left angle link','H1','Right angle link','H2','Lone pair 1','Lone pair 2','98138 gray center cap']
obs=[bpy.data.objects[n] for n in names]
# Nominal oxygen = intersection of lateral stud axes (0,10,0 LDU).
# Hydrogen = halfway through the flat tile on its own cylindrical axis (0,4,0 LDU).
scale=.04
mates={(0,1),(0,3),(0,5),(0,6),(0,7),(1,2),(3,4)}
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def angle(a,b): return math.degrees(math.acos(max(-1,min(1,a.normalized().dot(b.normalized())))))
rows=[]; collisions=[]; jointmax=0
for fr in range(1,73):
 s.frame_set(fr);bpy.context.view_layer.update()
 O=obs[0].matrix_world@Vector((0,10*scale,0))
 H=[obs[i].matrix_world@Vector((0,4*scale,0))-O for i in (2,4)]
 E=[obs[i].matrix_world@Vector((0,4*scale,0))-O for i in (5,6)]
 # Axis end of inserted bar in its CAD frame vs the known port location.
 T=Vector((-10.0104,19.6673,0))*scale
 for i,n in [(1,Vector((1,0,0))),(3,Vector((0,0,1)))]:
  bar=obs[i].matrix_world@T
  port=obs[0].matrix_world@(Vector((0,10,0))*scale+6*scale*n)
  jointmax=max(jointmax,(bar-port).length/scale)
 th=angle(*H); target=model["theta0_deg"]+model["amplitude_deg"]*math.sin(2*math.pi*(fr-1)/72)
 rows.append(dict(frame=fr,theta=th,target=target,error=th-target,OH=[h.length/scale for h in H],electron_angle=angle(*E),
  midpoint=(H[0]+H[1]).normalized()[:],oxygen=O[:],
  marker_H_angles_deg=[[angle(h,e) for e in E] for h in H],
  marker_bisector_antiparallel_error_deg=angle(H[0]+H[1],-E[0]-E[1]),
  marker_H_plane_angle_deg=min(angle(H[0].cross(H[1]),E[0].cross(E[1])),180-angle(H[0].cross(H[1]),E[0].cross(E[1])))))
 trees=[tree(o) for o in obs]
 for i,j in combinations(range(8),2):
  if (i,j) not in mates:
   overlap=trees[i].overlap(trees[j])
   if overlap: collisions.append([fr,names[i],names[j],len(overlap)])
report=dict(rows=rows,max_angle_error_deg=max(abs(x['error']) for x in rows),range_angle=[min(x['theta'] for x in rows),max(x['theta'] for x in rows)],OH_range_ldu=[min(min(x['OH']) for x in rows),max(max(x['OH']) for x in rows)],electron_angle_max_error_deg=max(abs(x['electron_angle']-90) for x in rows),max_joint_alignment_error_ldu=jointmax,nonmating_surface_intersections=collisions)
report["marker_geometry"]={
 "interpretation":"red caps are count-only symbolic labels, not electron-domain directions",
 "nominal_pose":{k:rows[0][k] for k in ("marker_H_angles_deg","marker_bisector_antiparallel_error_deg","marker_H_plane_angle_deg")},
 "range_bisector_error_deg":[min(x['marker_bisector_antiparallel_error_deg'] for x in rows),max(x['marker_bisector_antiparallel_error_deg'] for x in rows)],
 "range_plane_angle_deg":[min(x['marker_H_plane_angle_deg'] for x in rows),max(x['marker_H_plane_angle_deg'] for x in rows)],
 "range_H_marker_angle_deg":[min(v for x in rows for a in x['marker_H_angles_deg'] for v in a),max(v for x in rows for a in x['marker_H_angles_deg'] for v in a)],
 "min_H_swap_angle_mismatch_deg":min(max(abs(x['marker_H_angles_deg'][0][i]-x['marker_H_angles_deg'][1][i]) for i in (0,1)) for x in rows)}
Path('cad_audit.json').write_text(json.dumps(report,indent=2))
print({k:v for k,v in report.items() if k!='rows'})
