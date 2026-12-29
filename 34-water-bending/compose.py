import json,math,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator
P=Path(__file__).resolve().parent;out=P
data=json.load(open(P/'correlated.json'))
arr=np.array(sorted((q['theta'],q['mu_debye']) for q in data if q['basis']=='aug-cc-pvtz' and q['field']==.0002))
mu=PchipInterpolator(arr[:,0],arr[:,1]);theta0=104.5424
W,H=1280,720
BG=(15,30,43);TEXT=(236,243,247);SUB=(155,185,201);ACC=(91,211,220);BLUE=(63,149,235);GRAY=(180,192,204)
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
 theta=theta0+10*math.sin(2*math.pi*(fr-1)/72);dip=float(mu(theta))
 im=Image.new('RGB',(W,H),BG);render=Image.open(s).convert('RGB').resize((720,720),Image.Resampling.LANCZOS);im.paste(render,(0,0))
 draw=ImageDraw.Draw(im)
 # right side: concise scientific annotation and actual vector direction.
 x=754
 draw.text((x,36),'WATER',font=F['title'],fill=TEXT)
 draw.text((x,90),'Gas-phase IR bend  ·  1,595 cm⁻¹ (measured)',font=F['sub'],fill=SUB)
 draw.line((x,129,1240,129),fill=(52,79,97),width=2)
 draw.text((x,149),'H–O–H angle',font=F['label'],fill=SUB)
 draw.text((x,178),f'{theta:.2f}°',font=F['metric'],fill=TEXT)
 draw.text((1018,149),'Dipole magnitude',font=F['label'],fill=SUB)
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
 draw.text((x,386),'Calculated dipole vs. bend angle',font=F['head'],fill=TEXT)
 # chart
 l,t,r,bt=800,438,1232,596
 x0,x1=94.5424,114.5424;y0,y1=1.65,2.02
 def xy(a,v):return l+(a-x0)/(x1-x0)*(r-l),bt-(v-y0)/(y1-y0)*(bt-t)
 for v in (1.70,1.85,2.00):
  _,Y=xy(x0,v);draw.line((l,Y,r,Y),fill=(43,65,81),width=1);draw.text((l-12,Y),f'{v:.2f}',font=F['axis'],fill=SUB,anchor='rm')
 for a in [95,105,114]:
  X,_=xy(a,y0);draw.text((X,bt+10),f'{a}°',font=F['axis'],fill=SUB,anchor='mt')
 draw.line((l,t,l,bt,r,bt),fill=(102,131,148),width=1)
 aa=np.linspace(x0,x1,201);draw.line([xy(a,float(mu(a))) for a in aa],fill=ACC,width=3)
 X,Y=xy(theta,dip);draw.line((X,Y,X,bt),fill=(97,151,160),width=1);draw.ellipse((X-6,Y-6,X+6,Y+6),fill=ACC,outline=TEXT,width=2)
 draw.text((x,640),'CCSD(T)/aug-cc-pVTZ · fixed O–H length',font=F['small'],fill=SUB)
 draw.text((x,669),'±10° illustrative · 3 s/cycle (physical 20.9 fs)',font=F['small'],fill=SUB)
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
