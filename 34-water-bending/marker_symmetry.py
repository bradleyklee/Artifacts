"""Independent LDraw audit and finite port-assignment obstruction.

Assumptions: 4733 hub, two 65578 links directly on distinct studs, one
98138 blue tile per link, two 98138 red tiles directly on two other
studs with 90 degree separation, grey tile on unused stud; O at
(0,10,0) LDU and direct-fit roll cone as in README. No additional
adapters or changes in connection depth. This is not a proof for all
possible eight-piece LEGO assemblies.
"""
from itertools import combinations
from pathlib import Path
import json
import numpy as np
P=Path(__file__).resolve().parent

def angle(a,b):
    return float(np.rad2deg(np.arccos(np.clip(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b),-1,1))))

O=np.array([0.,10,0.])
H=[];E=[]
for line in (P/'Water_Eight_Piece.ldr').read_text().splitlines():
    fields=line.split()
    if fields[:2] not in (['1','1'],['1','4']) or fields[-1]!='98138.dat':
        continue
    pos=np.array(fields[2:5],float);R=np.array(fields[5:14],float).reshape(3,3)
    (H if fields[1]=='1' else E).append(pos+R@np.array([0.,4,0])-O)
assert len(H)==len(E)==2
nominal=dict(HOH_deg=angle(*H),OH_ldu=[float(np.linalg.norm(h)) for h in H],
    marker_H_angles_deg=[[angle(h,e) for e in E] for h in H],
    marker_bisector_antiparallel_error_deg=angle(H[0]+H[1],-E[0]-E[1]),
    marker_H_plane_angle_deg=min(angle(np.cross(*H),np.cross(*E)),180-angle(np.cross(*H),np.cross(*E))))
assert abs(nominal['HOH_deg']-104.5424)<1e-5
assert abs(angle(*E)-90)<1e-8
T=np.array([-10.0104,23.6673,0.])
a=6+T@np.array([-1,1,0])/np.sqrt(2)
b=T@np.array([1,1,0])/np.sqrt(2)
assert a>b>0
ports={'+x':(1,0,0),'-x':(-1,0,0),'+z':(0,0,1),'-z':(0,0,-1),'-y':(0,-1,0)}
ports={k:np.array(v) for k,v in ports.items()}
# For a direct-fit hydrogen link h=a*n+b*u, u is unit and n.u=0.
# Any two red axes are orthogonal. C2v reflection fixing E1,E2 swaps
# H1,H2, so h1-h2 is parallel to their plane normal. If either H
# stud axis lies in the red plane, projection of h1-h2 onto that axis
# has magnitude >=a-b (distinct stud axes), or exactly 2a
# (opposite stud axes). Thus both H studs must be normal to red plane.
# Opposing normal studs give max cos(HOH)=(b^2-a^2)/(a^2+b^2).
min_opposing_angle=angle(np.array([a,b,0]),np.array([-a,b,0]))
assert min_opposing_angle>104.5424+8.85091
assignments=[]
for ekeys in combinations(ports,2):
    e1,e2=(ports[k] for k in ekeys)
    if np.dot(e1,e2)!=0:continue
    normal=np.cross(e1,e2)
    for hkeys in combinations([k for k in ports if k not in ekeys],2):
        h1,h2=(ports[k] for k in hkeys)
        both_normal=all(abs(np.dot(h,normal))==1 for h in (h1,h2))
        if both_normal:
            assert np.array_equal(h1,-h2)
        assignments.append(dict(red=ekeys,blue_links=hkeys,
            unused=next(k for k in ports if k not in ekeys+hkeys),
            obstruction='opposed H axes: angle too wide' if both_normal else 'H swap reflection impossible'))
assert len(assignments)==24
assert sum(x['obstruction'].startswith('opposed') for x in assignments)==4
result=dict(nominal_static_LDraw=nominal,
    roll_cone_axial_ldu=a,roll_cone_transverse_ldu=b,
    nonzero_projection_lower_bound_ldu=a-b,
    opposing_port_min_HOH_deg=min_opposing_angle,
    candidate_assignments=len(assignments),assignments=assignments)
if __name__=='__main__':
    (P/'marker_symmetry.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    print("PASS: nominal defect reproduced; 24 direct-fit assignments excluded under stated assumptions.")
