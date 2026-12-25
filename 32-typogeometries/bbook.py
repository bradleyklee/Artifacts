import json, math, numpy as np, sys, hashlib, os
from pathlib import Path
from functools import lru_cache
from collections import Counter
from itertools import permutations
from PIL import Image
from fontTools.ttLib import TTFont as FontToolsTTFont
from fontTools.pens.boundsPen import BoundsPen
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
base=Path.cwd(); root=base/'ldraw'; W,H=842,595
def font_path(filename, fallback):
    candidate=base/'fonts'/filename
    return str(candidate if candidate.exists() else Path(fallback))
fonts={'Body':font_path('DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),'Bold':font_path('DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),'Mono':font_path('DejaVuSansMono.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'),'Display':font_path('PlayfairDisplay_700Bold.ttf','/usr/share/fonts/truetype/artifacts/playfair-display/PlayfairDisplay_700Bold.ttf')}
for n,f in fonts.items():pdfmetrics.registerFont(TTFont(n,f))
ink='#31382C';muted='#726F61';green='#416C4A';red='#BE4033';teal='#387E73';line='#D8CDB3';bg='#FAF4E6';paper='#FFFDF8'
palette={70:'#9D5C32',308:'#724129',84:'#D19A57',2:'#63A34B',4:'#D94D37',25:'#F1A039'}
r=json.load(open('asym_results.json'))[1];rec=[]
for ln in r['parts']:
    s=ln.split();n=np.array(list(map(float,s[2:14])));rec.append((s[-1][:-4],int(s[1]),n[3:].reshape(3,3),n[:3]))
assert len(rec)==33 and r['tree']=='(1,((1,1),((1,1),1)))'
groups=[[0,1,2],[3,4],[5],[6,7,8,9,10],[11,12,13],list(range(14,21)),[21,22,23,31,32],list(range(24,31))]
assert sorted(sum(groups,[]))==list(range(33))
states=[sum(groups[:i+1],[]) for i in range(len(groups))]
I=np.eye(3)
def col(s):return HexColor(s)
def txt(x,y,s,size=12,fon='Body',color=ink,align='left'):
    c.setFillColor(col(color));c.setFont(fon,size);{'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,H-y-size*.81,s)
def rect(x,y,w,h,fill=paper,stroke=None,rad=0):
    c.setFillColor(col(fill));c.setStrokeColor(col(stroke or fill));c.setLineWidth(.7)
    if rad:c.roundRect(x,H-y-h,w,h,rad,fill=1,stroke=bool(stroke))
    else:c.rect(x,H-y-h,w,h,fill=1,stroke=bool(stroke))
def line2(a,b,color=line,width=1):
    c.setStrokeColor(col(color));c.setLineWidth(width);c.setLineCap(1);c.line(a[0],H-a[1],b[0],H-b[1])
def wrap(s,x,y,w,size=11,fon='Body',color=ink,leading=15):
    ss=''
    for v in s.split():
        q=(ss+' '+v).strip()
        if pdfmetrics.stringWidth(q,fon,size)>w and ss:txt(x,y,ss,size,fon,color);y+=leading;ss=v
        else:ss=q
    if ss:txt(x,y,ss,size,fon,color);y+=leading
    return y
def disk(x,y,rad,fill,stroke=None):
    c.setFillColor(col(fill));c.setStrokeColor(col(stroke or fill));c.setLineWidth(.65);c.circle(x,H-y,rad,fill=1,stroke=bool(stroke))
_font=FontToolsTTFont(fonts['Bold'])
_glyphs=_font.getGlyphSet();_cmap=_font.getBestCmap();_upm=_font['head'].unitsPerEm
def centered_number(x,y,n,r,size):
    disk(x,y,r,green)
    ch=str(n);pen=BoundsPen(_glyphs);_glyphs[_cmap[ord(ch)]].draw(pen)
    xmin,ymin,xmax,ymax=pen.bounds;scale=size/_upm
    c.setFont('Bold',size);c.setFillColor(col('#FFFFFF'))
    c.drawString(x-(xmin+xmax)*scale/2,H-y-(ymin+ymax)*scale/2,ch)
def arrow(a,b,color=teal,dash=False):
    a=np.array(a);b=np.array(b);d=b-a;length=np.linalg.norm(d)
    if length<5:return
    d=d/length;c.setDash(4,3) if dash else c.setDash();line2(a,b,color,1.7);c.setDash()
    side=np.array([-d[1],d[0]]);p=b-d*8+side*3.5;q=b-d*8-side*3.5
    c.setFillColor(col(color));pa=c.beginPath();pa.moveTo(b[0],H-b[1]);pa.lineTo(p[0],H-p[1]);pa.lineTo(q[0],H-q[1]);pa.close();c.drawPath(pa,fill=1,stroke=0)
def locate(name):
    name=name.lower().replace('\\','/')
    for d in ['parts','p']:
        q=root/d/name
        if q.exists():return q
    raise FileNotFoundError(name)
@lru_cache(None)
def mesh(name):
    fs=[];es=[]
    for l in (z.split() for z in locate(name).read_text(errors='replace').splitlines()):
        if not l:continue
        if l[0]=='1':
            v=np.array([float(x) for x in l[2:14]]);A=v[3:].reshape(3,3);ff,ee=mesh(' '.join(l[14:]))
            fs.extend(g@A.T+v[:3] for g in ff);es.extend(g@A.T+v[:3] for g in ee)
        elif l[0] in ('3','4'):fs.append(np.array([float(x) for x in l[2:]]).reshape(-1,3))
        elif l[0] in ('2','5'):es.append(np.array([float(x) for x in l[2:]]).reshape(-1,3))
    return fs,es
def view(a,e):
    a,e=map(math.radians,(a,e));v=np.array([math.cos(a)*math.cos(e),-math.sin(e),math.sin(a)*math.cos(e)]);rr=np.cross(np.array([0.,-1.,0.]),v);rr/=np.linalg.norm(rr);u=np.cross(v,rr);return v,rr,u
# Generate each original CAD illustration in a single smooth, ink-outline toon pipeline.
toon_dir=base/'toon_renders';toon_dir.mkdir(exist_ok=True)
toon_jobs={};toon_meshes={}
mode=os.environ.get('TOON_MODE','use')
def diagram(records,x,y,w,h,a=95,e=19,arrows=(),mark=None,edge=.75):
    v,rr,u=view(a,e);pts=[];items=[]
    for p,co,A,b in records:
        fs,_=mesh(p+'.dat')
        if p not in toon_meshes:toon_meshes[p]=[f.tolist() for f in fs]
        for f in fs:pts.append(f@A.T+b)
        items.append([p,co,A.tolist(),b.tolist()])
    pts=np.vstack(pts)
    if arrows:pts=np.vstack([pts,np.array([q for aa in arrows for q in aa])])
    pp=np.array([pts@rr,pts@u]);lo=pp.min(axis=1);hi=pp.max(axis=1);sc=min(w/max(hi[0]-lo[0],1),h/max(hi[1]-lo[1],1))*.90;mid=(lo+hi)/2
    def project(q):return np.array([x+w/2+(q@rr-mid[0])*sc,y+h/2-(q@u-mid[1])*sc])
    job={'items':items,'w':w,'h':h,'basis':[rr.tolist(),u.tolist(),v.tolist()],'mid':mid.tolist(),'scale':sc}
    key=hashlib.sha256(json.dumps(job,sort_keys=True).encode()).hexdigest()[:16]
    toon_jobs[key]=job
    if mode=='use':
        path=toon_dir/(key+'.png');assert path.exists(),path
        c.drawImage(ImageReader(str(path)),x,H-y-h,w,h,mask='auto')
    for aa,bb in arrows:
        P,Q=project(aa),project(bb);delta=Q-P;ln=np.linalg.norm(delta)
        if ln>11:arrow(P+delta/ln*3,Q-delta/ln*3,dash=True)
    if mark is not None:
        p=project(mark);c.setStrokeColor(col(teal));c.setLineWidth(1.6);c.setDash(3,3);c.circle(p[0],H-p[1],12,fill=0,stroke=1);c.setDash()
        q=np.array([p[0]+(34 if p[0]<x+w/2 else -34),p[1]-23]);arrow(q,p+(q-p)/np.linalg.norm(q-p)*13)
def st(ids):return [rec[j] for j in ids]
def localize(group):
    _,_,A,b=group[0];R=np.diag([1.,-1.,-1.])@A.T;return [(p,co,R@Q,R@(q-b)) for p,co,Q,q in group]
def shift(g,d):
    p,co,A,b=g;return p,co,A,b+np.asarray(d)
def card(x,y,s):
    rect(x,y,29,37,paper,line,5);txt(x+14.5,y+5,s,24,'Body',red if s in '♥♦' else ink,'center')
def partrow(ids,x,y,cell=54):
    counts=Counter((rec[j][0],rec[j][1]) for j in ids)
    for k,((p,co),num) in enumerate(counts.items()):
        xx=x+k*cell;txt(xx+(cell-5)/2,y-2,'×'+str(num),9,'Bold',green,'center');diagram([(p,co,I,np.zeros(3))],xx+3,y+10,cell-11,23,45,28,edge=.43);txt(xx+(cell-5)/2,y+34,p,8,'Body',muted,'center')
def heading(p,title,sub=''):
    rect(0,0,W,H,bg);rect(0,0,W,6,green);txt(28,18,'TYPOGEOMETRIES',9,'Bold',green);txt(814,18,'SIX LEAFS BINARY TREE',9,'Bold',green,'right');txt(28,42,title,26,'Display',ink)
    if sub:txt(29,79,sub,11,'Body',muted)
    line2((28,101),(814,101),line)
def footer(p,note=''):
    line2((28,554),(814,554),line)
    if note:txt(28,565,note,9,'Body',muted)
    txt(814,564,str(p),11,'Bold',green,'right');c.showPage()
def stepnum(n,x,y):
    centered_number(x+17,y+17,n,17,23)
def stage_panel(x,y,w,h,i,title,desc,code=None,suit=None,angle=95,elev=19):
    rect(x,y,w,h,paper,line,8);stepnum(i+1,x+12,y+10);txt(x+53,y+15,title,16,'Bold')
    if suit:card(x+w-43,y+8,suit)
    n=len(Counter((rec[j][0],rec[j][1]) for j in groups[i]));cell=min(56,(w-26)/n);partrow(groups[i],x+14,y+60,cell)
    line2((x+12,y+105),(x+w-12,y+105),line,.6)
    marker=rec[groups[i][0]+2][3] if i>=3 else (rec[5][3] if i==2 else None)
    diagram(st(states[i]),x+20,y+112,w-40,h-186,angle,elev,mark=marker,edge=.72)
    if code:txt(x+w/2,y+h-59,code,12,'Mono',ink,'center')
    wrap(desc,x+15,y+h-34,w-30,9.5,'Body',muted,13)
if 'angles' in sys.argv:
    c=canvas.Canvas('/tmp/B_angle_drawings.pdf',pagesize=(W,H));rect(0,0,W,H,bg)
    for i,a in enumerate(range(0,360,45)):
        x=i%4*210;y=i//4*297;diagram(rec,x+6,y+8,198,253,a,19,edge=.55);txt(x+105,y+268,str(a)+'°',12,'Bold',ink,'center')
    c.save();raise SystemExit
angle=int(sys.argv[1]) if len(sys.argv)>1 else 95
out=base/('Typogeometries_Bonsai_B_Illustrated_Build_Manual.pdf' if mode=='use' else 'toon_renders/layout_draft.pdf')
c=canvas.Canvas(str(out),pagesize=(W,H),invariant=1);c.setTitle('Typogeometries: Six leafs binary tree - Illustrated Building Manual');c.setAuthor('Typogeometries')
# cover: match the illustration's cream surroundings using its sampled edge palette.
art=base/'generated_images/exec-81d2fefe-0f17-4474-88ac-806d7feba286.png'
im=np.asarray(Image.open(art).convert('RGB'))
# same aspect ratio as the original, with an edge-matched page background
ax,ay,aw,ah=422,65,380,380*im.shape[0]/im.shape[1]
for iy in range(H):
    yy=int(np.clip((iy-ay)/ah*im.shape[0],0,im.shape[0]-1))
    ylo=max(0,yy-14); yhi=min(im.shape[0],yy+15)
    rgb=np.median(np.concatenate([im[ylo:yhi,:9,:].reshape(-1,3),im[ylo:yhi,-9:,:].reshape(-1,3)],axis=0),axis=0)
    rect(0,iy,W,1.2,'#%02x%02x%02x'%tuple(map(int,rgb)))
c.drawImage(ImageReader(str(art)),ax,H-ay-ah,aw,ah,mask='auto')
rect(0,0,W,7,green);txt(34,28,'TYPOGEOMETRIES',19,'Bold',green)
txt(32,91,'Six leafs',55,'Display');txt(32,157,'binary tree',55,'Display');txt(35,242,'ILLUSTRATED BUILDING MANUAL',14,'Bold',green)
txt(35,274,'Example build sequence',10,'Bold',green)
for i,suit in enumerate('♥♣♠♦♠'):card(35+i*50,290,suit)
txt(35,343,'33 pieces  •  5 nodes  •  6 leaf caps',11,'Bold',muted);txt(35,384,'Target code',10,'Bold',green);txt(35,406,r['tree'],16,'Mono')
wrap('Build the asymmetric tree, explore its possible construction sequences, then sculpt its silhouette.',35,445,345,13,'Body',muted,18)
footer(1,'Experimental construction: verify fit and balance on a physical model.')
# stand
heading(2,'Build the stand','Add the pieces shown at the top of each frame.')
for i,desc in enumerate(['Stack the three orange plates.','Insert one claw into each hollow stud.','Clip in the T-bar; leave the third tube free.']):
    stage_panel(28+i*263,117,250,419,i,['Stack plates','Clip supports','Fit the T-bar'][i],desc,angle=45,elev=32)
footer(2,'The T-bar can tilt; the free tube is the mounting point for the tree.')
# module grammar
heading(3,'Make a branch unit','Core shown root-down: the angled unit appears above the straight plate. Cap terminals marked 1.')
gg=localize(st([6,7,8,9,10]))
for i,(ids,mask,label,desc) in enumerate([([6],[gg[0]],'A  Start','Straight-bar plate'),([7],gg[:2],'B  Add angled bar','Insert into 32828’s underside (inverted view).'),([8],gg[:3],'C  Add collar','The collar is the root.')]):
    x=28+i*263;y=114;w=250;h=208;rect(x,y,w,h,paper,line,7);txt(x+11,y+9,label,13,'Bold');partrow(ids,x+15,y+32);diagram(mask,x+35,y+74,w-70,104,85,25,edge=.65);txt(x+w/2,y+h-20,desc,10,'Body',muted,'center')
variants=[('♣','(+,+)',[11,12,13],'Both open'),('♥','(1,+)',[6,7,8,9,10],'Cap straight'),('♦','(+,1)',[21,22,23,31,32],'Cap angled'),('♠','(1,1)',list(range(14,21)),'Cap both')]
for i,(s,code,ids,lab) in enumerate(variants):
    x=28+i*198.5;y=337;w=190;h=200;rect(x,y,w,h,paper,line,7);card(x+10,y+9,s);txt(x+48,y+16,code,14,'Mono');diagram(localize(st(ids)),x+16,y+49,w-32,118,90,20,edge=.55);txt(x+w/2,y+h-24,lab,10,'Bold',ink,'center')
footer(3,'L = straight bar; R = angled bar. Place 32607 leaves on capped terminals, then press on 98138 tiles.')
# 5 step tree build
spec=[('Plant the heart','Mount the heart unit on the free T-bar tube.','(1,+)','♥'),('Grow the club','Attach the club to the heart’s open angled branch.','(1,(+,+))','♣'),('Close left','Attach the spade to the straight branch of the club.','(1,((1,1),+))','♠'),('Extend right','Attach the diamond to the club’s angled branch.','(1,((1,1),(+,1)))','♦'),('Complete the canopy','Attach the last spade to the diamond’s open straight branch.','(1,((1,1),((1,1),1)))','♠')]
for page,start in ((4,0),(5,2)):
    heading(page,'Grow the tree','Build one node from the next card. Add it at the indicated joint.')
    for j in range(2):
        i=start+j;title,desc,code,s=spec[i];stage_panel(28+j*397,117,389,419,i+3,title,desc,code,s,angle=angle,elev=19)
    footer(page,'The dashed teal circle identifies the joint receiving the new node.')
# final
heading(6,'Complete the canopy','The fifth and final card closes the remaining open branch.')
rect(28,116,786,422,paper,line,8);stepnum(8,43,130);txt(88,136,'Attach the last spade',18,'Bold');card(44,177,'♠');partrow(groups[7],44,225,59)
txt(43,289,'Final code',12,'Bold',green);txt(43,310,spec[4][2],15,'Mono');wrap(spec[4][1],43,345,310,12,'Body',muted,17);rect(43,391,310,134,paper,line,6);txt(54,403,'Joint detail',11,'Bold',green);wrap('Rotated view of the diamond and last spade only.',54,424,105,9.5,'Body',muted,13);diagram(st(groups[6]+groups[7]),158,394,189,124,225,23,mark=rec[26][3],edge=.65)
diagram(rec,376,127,415,394,angle,19,mark=rec[26][3],edge=.85)
footer(6,'All six terminals are capped. Adjust the joints and T-bar for an upright, balanced silhouette.')
# Enumerate all connected orders of the fixed target tree, quotienting identical spades.
# H -> C, C -> S_left and D, D -> S_right.
edges={(0,1),(1,2),(1,3),(3,4)}
labs='♥♣♠♦♠'
orders=[p for p in permutations(range(5)) if all(any((i,j) in edges or (j,i) in edges for j in p[:k]) for k,i in enumerate(p) if k)]
words={''.join(labs[i] for i in p) for p in orders}
assert len(orders)==28 and len(words)==20
assert [sum(p[0]==i for p in orders) for i in range(5)]==[3,12,3,8,2]
assert Counter(Counter(''.join(labs[i] for i in p) for p in orders).values())=={1:12,2:8}
suitorder='♥♣♠♦'
byfirst={s:sorted((w for w in words if w[0]==s),key=lambda w:tuple(suitorder.index(a) for a in w)) for s in suitorder}
# challenge
heading(7,'What other sequences are valid?','Use the same five branch units to construct exactly the same ordered binary tree.')
rect(28,116,458,423,paper,line,8)
txt(45,130,'Construction rules',16,'Bold',green)
y=155
rules=[
    'Choose a permutation of the five branch units to form an ordered sequence. Treat the two spades as identical.',
    'One unit joins another by inserting its uncapped straight or angled bar into the root of the other unit.',
    'Start by joining the first and second units together.',
    'While another unit remains, take the next unit and attach it to the aggregate, either at an open terminal or around its root. Keep one connected component; do not detach units.',
    'If the aggregate and the next unit admit no valid joins, that attachment path fails. If every path fails before completion, the permutation is invalid. Do not count it.',
    'If all units can be attached, but every completed pattern differs from the target, the permutation is invalid. Do not count it.',
    'If all units attach and at least one choice of attachments recovers the target, the permutation is valid. Count it once.'
]
for n,t in enumerate(rules,1):
    centered_number(53,y+8,n,10,11)
    y=wrap(t,72,y,397,10.7,'Body',ink,14)+7
assert y<503, y
line2((45,505),(469,505),line,.6)
txt(45,514,'Mount the finished root on the stand only after solving.',9.8,'Bold',muted)
rect(502,116,312,423,paper,line,8)
txt(519,130,'The target',16,'Bold',green)
txt(658,159,r['tree'],16,'Mono',ink,'center')
# The target is defined only by the typogeometric code. The picture illustrates it.
diagram(st(list(range(6,33))),540,187,236,232,angle,19,edge=.75)
txt(658,423,'20 valid permutations',22,'Display',green,'center')
wrap('Can you write down all 20? The example build on pages 4–6 is one of them.',519,458,278,11.5,'Body',ink,15)
wrap('Hint: the first unit need not be the final root.',519,505,278,10,'Bold',muted,14)
footer(7,'Exactly 20 of the 60 distinct permutations admit at least one successful construction.')
# answer
heading(8,'Answer key','The 20 distinct sequences, grouped by their first card.')
def sequence(x,y,word):
    for i,suit in enumerate(word):
        xx=x+i*25;rect(xx,y,22,25,paper,line,4);txt(xx+11,y+3,suit,16,'Body',red if suit in '♥♦' else ink,'center')
for j,suit in enumerate(suitorder):
    x=28+j*198.5;rect(x,116,190,300,paper,line,8)
    card(x+13,127,suit);txt(x+53,135,f'{len(byfirst[suit])} sequences',12,'Bold',green)
    for i,word in enumerate(byfirst[suit]):sequence(x+22,175+i*29,word)
rect(28,429,786,109,paper,line,8)
txt(43,441,'Why exactly 20?',15,'Bold',green)
wrap('There are 5! / 2! = 60 suit orders. A wrong join cannot be repaired without detaching a unit. Root the target at the first node: valid orders interleave the child-subtree orders, preserving each ancestor before its descendants. Starting at heart, club, left spade, diamond, right spade gives 3 + 12 + 3 + 8 + 2 = 28 labeled orders. Eight suit words each occur twice and twelve occur once: 8 × 2 + 12 = 28. Thus 8 + 12 = 20 distinct valid orders.',43,466,756,11,'Body',ink,15)
footer(8,'A connected prefix is sufficient: the next node either joins at an open terminal or becomes the new root.')
# inventory
heading(9,'Parts inventory','All pieces used in this construction. Colors are design choices, not availability guarantees.')
parts=[('32828',5,'Straight bar',70),('65578',5,'Angled bar',308),('85861',5,'Hollow collar',84),('32607',6,'Leaf cluster',2),('98138',6,'Round tile',4),('35480',3,'Rounded plate',25),('48729b',2,'Claw',70),('4697b',1,'T-bar',308)]
for i,(p,q,name,co) in enumerate(parts):
    x=28+(i%4)*198.5;y=117+(i//4)*180;rect(x,y,190,167,paper,line,7);txt(x+95,y+9,'×'+str(q),17,'Bold',green,'center');diagram([(p,co,I,np.zeros(3))],x+28,y+32,134,72,45,25,edge=.67);txt(x+95,y+111,p,17,'Bold',ink,'center');txt(x+95,y+137,name,11,'Body',muted,'center')
txt(28,490,'33 pieces total',17,'Bold',green);txt(814,490,'One heart / one club / two spades / one diamond',12,'Bold',muted,'right');txt(28,527,'Part drawings from LDraw.org geometry (CC BY 4.0), contributors M. Forsberg, P. Hurbain, W. Tschager, M. Klein et al.',8,'Body',muted);footer(9,'Experimental model. Physical fit, part colors, and stability still need real-world verification.')
c.save();print(out)
if mode=='collect':
    (toon_dir/'manifest.json').write_text(json.dumps({'jobs':toon_jobs,'meshes':toon_meshes,'palette':palette}))
    print('jobs',len(toon_jobs))
