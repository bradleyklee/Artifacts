import json,math,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from coherent_model import density
P=Path(__file__).resolve().parent;out=P
model=json.load(open(P/'coherent_model.json'))
theta0=model['theta0_deg'];A=model['amplitude_deg'];mu0=model['mu0_D'];slope=model['fixed_r_dipole_slope_D_per_deg']
W,H=1280,720
BG=(15,30,43);TEXT=(236,243,247);SUB=(155,185,201);ACC=(91,211,220);BLUE=(63,149,235);GRAY=(180,192,204);DENSITY_RED=(145,53,61)
fontroot=Path('/usr/share/fonts/truetype/dejavu')
def font(n,bold=False):return ImageFont.truetype(str(fontroot/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),n)
F={k:font(n,b) for k,n,b in [('title',39,True),('small',17,False),('sub',19,False),('label',21,False),('metric',45,True),('axis',16,False),('head',23,True)]}
smooth=P/'smooth';smooth.mkdir(exist_ok=True)
panels=P/'panels';panels.mkdir(exist_ok=True)
# Each stored render is a real CAD pose. No optical frame interpolation.
frames=list(range(19,56,2))
# A softly illuminated blue studio backdrop, with no floor or display support.
yy,xx=np.mgrid[0:640,0:640]
rad=np.exp(-(((xx-320)/340)**2+((yy-345)/365)**2)*1.8)
vertical=yy/639
base=np.array([11.,23.,35.])+np.array([24.,43.,61.])*rad[...,None]+np.array([5.,8.,10.])*vertical[...,None]
backdrop=Image.fromarray(np.uint8(np.clip(base,0,255)),'RGB')
pre=P/'composited';pre.mkdir(exist_ok=True)
for fr in frames:
 raw=P/'frames'/f'frame_{fr:04d}.png';s=smooth/f'{fr:04d}.png'
 if not s.exists():
  fg=Image.open(raw).convert('RGBA')
  bg=backdrop.copy();bg.paste(fg,(0,0),fg.getchannel('A'))
  q=pre/f'{fr:04d}.png';bg.save(q)
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(q),'-vf','nlmeans=s=7.5:p=5:r=11','-frames:v','1',str(s)],check=True)
 co=math.sin(2*math.pi*(fr-1)/72);theta=theta0+A*co;dip=mu0+slope*A*co
 im=Image.new('RGB',(W,H),BG);render=Image.open(s).convert('RGB').resize((720,720),Image.Resampling.LANCZOS);im.paste(render,(0,0))
 draw=ImageDraw.Draw(im)
 # right side: concise scientific annotation and actual vector direction.
 x=754
 draw.text((x,36),'WATER',font=F['title'],fill=TEXT)
 draw.text((x,90),'50/50 coherent bend · 1,595 cm⁻¹ (measured)',font=F['sub'],fill=SUB)
 draw.line((x,129,1240,129),fill=(52,79,97),width=2)
 draw.text((x,149),'Mean H–O–H angle',font=F['label'],fill=SUB)
 draw.text((x,178),f'{theta:.1f}°',font=F['metric'],fill=TEXT)
 draw.text((1018,149),'Mean dipole*',font=F['label'],fill=SUB)
 draw.text((1018,178),f'{dip:.2f} D',font=F['metric'],fill=ACC)
 # True planar molecular geometry, vector convention negative → positive.
 O=(996,284);L=100;half=math.radians(theta/2)
 hx=L*math.sin(half);hy=L*math.cos(half);Hs=[(O[0]-hx,O[1]+hy),(O[0]+hx,O[1]+hy)]
 for p in Hs:
  draw.line((O,p),fill=(139,157,170),width=5)
  draw.ellipse((p[0]-15,p[1]-15,p[0]+15,p[1]+15),fill=BLUE)
 draw.ellipse((O[0]-15,O[1]-15,O[0]+15,O[1]+15),fill=GRAY)
 # Angle arc and arrow; arrow magnitude proportional to calculated mu.
 rr=34;draw.arc((O[0]-rr,O[1]-rr,O[0]+rr,O[1]+rr),start=90-theta/2,end=90+theta/2,fill=TEXT,width=2)
 ax=O[0]+162;top=O[1]-10;bottom=top+48*dip
 draw.line((ax,top,ax,bottom-9),fill=ACC,width=5)
 draw.polygon([(ax-9,bottom-13),(ax+9,bottom-13),(ax,bottom)],fill=ACC)
 draw.text((ax+14,top+19),'μ',font=F['head'],fill=ACC)
 draw.text((x,386),'Angular probability density',font=F['head'],fill=TEXT)
 # Density with respect to y; horizontal axis in degrees. Shared y-scale.
 l,t,r,bt=773,435,1238,574
 ymin,ymax=-4,4;top_density=.52
 def xy(y,p):return l+(y-ymin)/(ymax-ymin)*(r-l),bt-p/top_density*(bt-t)
 ys=np.linspace(-4,4,321)
 for level in (.2,.4):
  _,Y=xy(0,level);draw.line((l,Y,r,Y),fill=(43,65,81),width=1)
 # A single color denotes the single angular density; left/right are integration regions, not distinct species.
 curve=[xy(y,float(density(y,co))) for y in ys]
 draw.polygon([(curve[0][0],bt)]+curve+[(curve[-1][0],bt)],fill=DENSITY_RED)
 draw.line([xy(y,float(density(y,co))) for y in ys],fill=TEXT,width=3)
 draw.line((l,bt,r,bt),fill=(102,131,148),width=1)
 xmid,_=xy(0,0);draw.line((xmid,t,xmid,bt),fill=(118,131,143),width=1)
 xm,_=xy(co,0);draw.line((xm,t,xm,bt),fill=ACC,width=3)
 draw.text((xm,t-6),"Mean",font=F["axis"],fill=ACC,anchor="mb")
 for deg in (80,90,105,120,130):
  X,_=xy((deg-theta0)/A,0);draw.text((X,bt+8),f'{deg}°',font=F['axis'],fill=SUB,anchor='mt')
 pl=.5-.5*math.sqrt(2/math.pi)*co
 draw.text((l,608),f'Left {100*pl:.0f}%',font=F['axis'],fill=SUB)
 draw.text((r,608),f'Right {100*(1-pl):.0f}%',font=F['axis'],fill=SUB,anchor='rt')
 draw.text((x,640),'*Linearized fixed-r CCSD(T) dipole expectation',font=F['small'],fill=SUB)
 draw.text((x,669),'±8.85° harmonic · 3 s/cycle (physical 20.9 fs)',font=F['small'],fill=SUB)
 im.save(panels/f'{fr:04d}.png')
# Start at equilibrium and let the model open/close in a 3-second period.
sequence=frames+frames[-2:0:-1]
idx=sequence.index(37);sequence=sequence[idx:]+sequence[:idx]
seqdir=P/'sequence';seqdir.mkdir(exist_ok=True)
for i,fr in enumerate(sequence*2):
 p=seqdir/f'{i:04d}.png'
 if p.exists():p.unlink()
 p.hardlink_to(panels/f'{fr:04d}.png')
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','12','-i',str(seqdir/'%04d.png'),'-c:v','libx264','-vf','fps=24,format=yuv420p','-crf','18','-movflags','+faststart',str(out/'Water_Bending.mp4')],check=True)
# One loop for an inline animated preview.
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','12','-i',str(seqdir/'%04d.png'),'-frames:v','36','-vf','scale=960:-1:flags=lanczos,split[v0][v1];[v0]palettegen=max_colors=128[p];[v1][p]paletteuse=dither=bayer:bayer_scale=2','-loop','0',str(out/'Water_Bending.gif')],check=True)
Image.open(panels/'0037.png').save(out/'Water_Bending_Still.png')
