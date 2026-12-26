"""Compile the approved-in-future science/figure records into the visual draft.
Run python make_figures.py then python build.py; outputs paper.pdf.
"""
import json, io, math, re, os
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.graphics import renderPDF
import fitz
from matplotlib import mathtext, font_manager
import matplotlib
matplotlib.use('Agg')
HERE=Path(__file__).resolve().parent
s=json.loads((HERE/'science.json').read_text()); fs=json.loads((HERE/'figures.json').read_text()); claims={c['id']:c for c in s['claims']}
pal=fs['palette']; INK=HexColor(pal['ink']); PAPER=HexColor(pal['paper']); GREY=HexColor(pal['neutral']); GOLD=HexColor(pal['accent']); BLUE=HexColor(pal['positive']); RUST=HexColor(pal['negative']); GREEN=HexColor(pal['stop'])
def register(name, paths):
    for f in paths:
        if Path(f).exists():
            pdfmetrics.registerFont(TTFont(name,f)); return
    raise RuntimeError('Missing required font '+name)
fontroot=os.getenv('ARTIFACT_FONTS','/usr/share/fonts/truetype/artifacts')
register('Display',[fontroot+'/playfair-display/PlayfairDisplay_700Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'])
register('Body',['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'])
register('Sans',['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'])
register('SansBold',['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])
register('BodyBold',['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'])
matplotlib.rcParams['mathtext.fontset']='stix'
W,H=612,792; M=35; BW=W-M*2; G=17; CW=(BW-G)/2
pdf=canvas.Canvas(str(HERE/'paper.pdf'),pagesize=(W,H),pageCompression=1)
pdf.setTitle(s['title']+' — '+s['subtitle']); pdf.setSubject('Aging spring, geometric field guide, revision 11'); pdf.setAuthor('Bradley Klee / Harm.On.ica')
warnings=[]
figure_placements=[]
current_page=0
def ptxt(txt,x,y,w,font='Body',size=10.3,leading=None,color=INK):
    style=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading or size*1.40,textColor=color,spaceAfter=0,allowWidows=1,allowOrphans=1)
    q=Paragraph(escape(txt).replace('\n','<br/>'),style); _,h=q.wrap(w,900)
    q.drawOn(pdf,x,y-h)
    return y-h
def label(txt,x,y,color=INK,size=11):
    pdf.setFillColor(color);pdf.setFont('SansBold',size);pdf.drawString(x,y-size,txt);return y-size-5
def rule(y,x=M,w=BW,color=GREY):
    pdf.setStrokeColor(color);pdf.setLineWidth(.55);pdf.line(x,y,x+w,y)
def header(page,first=False):
    global current_page
    current_page+=1
    pdf.setFillColor(PAPER);pdf.rect(0,0,W,H,fill=1,stroke=0)
    pdf.setFillColor(INK);pdf.setFont('SansBold',9);pdf.drawString(M,H-25,'DYNAMICS  /  FIELD GUIDE')
    pdf.setFont('Sans',9);pdf.drawRightString(W-M,H-25,'REVISION 11  •  EDUCATIONAL ARTIFACT')
    rule(H-34,color=INK)
    if first:
        pdf.setFont('Display',36);pdf.drawString(M,H-78,s['title'])
        pdf.setFillColor(RUST);pdf.setFont('Display',23);pdf.drawString(M,H-110,s['subtitle'])
        return H-125
    pdf.setFillColor(INK);pdf.setFont('Display',min(27,27*BW/pdfmetrics.stringWidth(page['heading'],'Display',27)));pdf.drawString(M,H-72,page['heading'])
    return H-87
def footer(n,topic):
    rule(29,color=INK)
    pdf.setFillColor(INK);pdf.setFont('Sans',8);pdf.drawString(M,16,topic)
    pdf.setFont('SansBold',8);pdf.drawRightString(W-M,16,f'{n:02d}  /  {len(s["pages"]):02d}')
    pdf.showPage()
def eq(eid,x,y,w,size=12.5):
    tex=claims[eid]['tex']
    buf=io.BytesIO(); prop=font_manager.FontProperties(size=size)
    try:
        mathtext.math_to_image('$'+tex+'$',buf,prop=prop,dpi=240,format='png',color=pal['ink'])
    except Exception as e:
        print('math error',eid,tex,e);raise
    buf.seek(0); im=Image.open(buf).convert('RGBA')
    # math_to_image uses transparent background where possible; crop to actual nonzero alpha; white fallback replaced.
    if im.getextrema()[3]==(255,255):
        a=im.convert('RGB'); import numpy as np
        arr=np.asarray(a).copy(); rgb=np.array([int(pal['ink'][i:i+2],16) for i in (1,3,5)])
        alpha=np.max(255-arr,axis=2).astype(float)/max(255-rgb); alpha=np.clip(alpha,0,1)
        rgba=np.empty((*alpha.shape,4),dtype=np.uint8);rgba[:,:,:3]=rgb;rgba[:,:,3]=(alpha*255).astype('uint8')
        im=Image.fromarray(rgba,'RGBA')
    bbox=im.getbbox();im=im.crop(bbox) if bbox else im
    wi,hi=im.size; ww=wi*72/240; hh=hi*72/240
    maxw=w-36
    factor=min(1,maxw/ww); ww*=factor;hh*=factor
    pdf.drawImage(ImageReader(im),x+(maxw-ww)/2,y-hh-3,ww,hh,mask='auto')
    pdf.setFillColor(GREY);pdf.setFont('Sans',6.8);pdf.drawRightString(x+w,y-hh/2-3,eid)
    return y-hh-8
def figure(fid,x,y,w,height):
    source=fitz.open(str(HERE/'figures'/f'{fid}.pdf'))
    dims=source[0].rect; scale=min(w/dims.width,height/dims.height)
    rw=dims.width*scale; rh=dims.height*scale
    figure_placements.append((current_page-1,fid,(x+(w-rw)/2,H-y,x+(w+rw)/2,H-y+rh)))
    source.close()
    return y-rh
def caption(txt,x,y,w):
    return ptxt(txt,x,y,w,'Sans',9.15,12.0,HexColor('#655F52'))-7
def section(sec,x,y,w,body_size=9.3,eq_size=12):
    y=ptxt(sec['heading'],x,y,w,'SansBold',11,13.2,INK)-4
    y=ptxt(sec['body'],x,y,w,size=body_size,leading=body_size*1.33)-3
    for e in sec['equations']:y=eq(e,x,y,w,eq_size)
    return y-4
def payoff(txt,y):
    # reserve at bottom, use dark green-grey key statement with gold rule
    sty=ParagraphStyle('call',fontName='BodyBold',fontSize=9.4,leading=13,textColor=INK)
    par=Paragraph(escape(txt),sty);_,hh=par.wrap(BW-20,900)
    height=hh+16; bottom=y-height
    pdf.setFillColor(HexColor('#E5E8DA'));pdf.rect(M,bottom,BW,height,fill=1,stroke=0)
    pdf.setFillColor(GREEN);pdf.rect(M,bottom,3,height,fill=1,stroke=0)
    par.drawOn(pdf,M+10,bottom+8)
    return bottom-5
def research_links(pg,y):
    y=ptxt(pg['references'],M,y,BW,'SansBold',8.3,11,INK)-3
    for link in pg.get('links',[]):
        txt=link['label']
        pdf.setFont('Sans',8.1);pdf.setFillColor(BLUE);pdf.drawString(M,y-8.1,txt)
        tw=pdfmetrics.stringWidth(txt,'Sans',8.1)
        if tw>BW: raise RuntimeError('Research link too long '+txt)
        pdf.linkURL(link['url'],(M,y-10.0,M+tw,y+1),relative=0,thickness=0)
        pdf.setStrokeColor(BLUE);pdf.setLineWidth(.3);pdf.line(M,y-9.3,M+tw,y-9.3)
        y-=12
    return y
def check(n,y):
    if y<35: warnings.append((n,y))
# 1
pg=s['pages'][0]; y=header(pg,True); y=ptxt(pg['lead'],M,y,BW,size=10.9,leading=14.9)-10
y=figure(pg['figure'],M,y,BW,215); y=caption(pg['caption'],M,y-3,BW)-3
rule(y,color=INK); y-=9
left=section(pg['sections'][0],M,y,CW,10.5,14); right=section(pg['sections'][1],M+CW+G,y,CW,10.5,14)
pdf.setStrokeColor(GREY);pdf.setLineWidth(.5);None
# vertical divider
pdf.line(M+CW+G/2,y,M+CW+G/2,min(left,right)+3)
y=min(left,right)-8
y=payoff(pg['payoff'],y);check(1,y);footer(1,'PHYSICS  →  GEOMETRY')
# 2
pg=s['pages'][1]; y=header(pg); y=ptxt(pg['lead'],M,y,BW,size=10.4,leading=14.2)-9
y=figure(pg['figure'],M,y,BW,244);y=caption(pg['caption'],M,y-2,BW)-2
rule(y,color=INK);y-=8
# Liouville + dilation columns, clock across
left=section(pg['sections'][0],M,y,CW,10.1,13.2)
right=section(pg['sections'][1],M+CW+G,y,CW,10.1,13.2)
y=min(left,right)-4;rule(y);y-=8
y=section(pg['sections'][2],M,y,BW,10.3,13.8)
y=payoff(pg['payoff'],y);check(2,y);footer(2,'CANONICAL AREA  →  DILATED AREA')
# 3
pg=s['pages'][2];y=header(pg);y=ptxt(pg['lead'],M,y,BW,size=10.3,leading=14)-7
y=figure(pg['figure'],M,y,BW,220);y=caption(pg['caption'],M,y-3,BW)-3
rule(y,color=INK);y-=8
# first and second columns (WKB many eqs, first include exact split below)
left=section(pg['sections'][0],M,y,CW,10.0,13.0)
left=section(pg['sections'][2],M,left-3,CW,10.0,13.0)
right=section(pg['sections'][1],M+CW+G,y,CW,10.0,13.0)
# useful explicit angle rate as extra cross-link and WKB correction meaning.
right=ptxt(pg['threshold_caption'],M+CW+G,right-2,CW,'Sans',8.8,11.5,INK)-4
y=min(left,right)-6
y=payoff(pg['payoff'],y);check(3,y);footer(3,'ROTATION  →  ANISOTROPIC COMPRESSION')
# 4
pg=s['pages'][3];y=header(pg);y=ptxt(pg['lead'],M,y,BW,size=10.3,leading=14)-8
y=figure(pg['figure'],M,y,BW,209);y=caption(pg['caption'],M,y-2,BW)-3
rule(y,color=INK);y-=9
# First row: sufficient condition and calibration. Last across with formula columns
left=section(pg['sections'][0],M,y,CW,10.0,13.4)
right=section(pg['sections'][1],M+CW+G,y,CW,10.0,13.4)
y=min(left,right)-2;rule(y);y-=7
sec=pg['sections'][2];y=label(sec['heading'],M,y);y=ptxt(sec['body'],M,y,BW,size=10.3,leading=13.8)-4
# equations 2 columns with one stacked left, one right
left=eq('I1',M,y,CW,13.4);left=eq('I3',M,left,CW,13.4)
right=eq('I2',M+CW+G,y,CW,13.4);right=eq('I9',M+CW+G,right,CW,13.4)
y=min(left,right)-4
y=payoff(pg['payoff'],y);check(4,y);footer(4,'INITIAL PHASE  →  TERMINAL VELOCITY')
# 5: stationary-release schedule; equal energy circles and coefficient plot.
pg=s['pages'][4];y=header(pg);y=ptxt(pg['lead'],M,y,BW,size=10.8,leading=14.8)-6
y=figure(pg['figure'],M,y,BW,220);y=caption(pg['caption'],M,y-2,BW)-2
rule(y,color=INK);y-=8
left=section(pg['sections'][0],M,y,CW,10.0,13.0)
right=section(pg['sections'][1],M+CW+G,y,CW,10.0,13.0)
y=min(left,right)-4;rule(y);y-=8
y=section(pg['sections'][2],M,y,BW,10.2,13.0)
y=payoff(pg['payoff'],y);check(5,y);footer(5,'STIFFNESS SCHEDULE  →  STOPPING ANGLE')
# 6: actual benchmark statistics and possible nonlinear potentials.
pg=s['pages'][5];y=header(pg);y=ptxt(pg['lead'],M,y,BW,size=10.3,leading=14)-4
y=figure(pg['figure'],M,y,BW,176);y=caption(pg['caption'],M,y-2,BW)-3
y=section(pg['sections'][0],M,y,BW,9.5,12.5)
# Table: two groups; phase budget, C, signed release coefficient, stop angle, class.
widths=[128,81,71,94,92,76]; xs=[M]
for w in widths:xs.append(xs[-1]+w)
hdr=['LAW','PHASE Φ∞','C','cₓ','STOP ANGLE','LIMIT']
pdf.setFillColor(INK);pdf.rect(M,y-22,BW,22,fill=1,stroke=0)
for j,txt in enumerate(hdr):
    pdf.setFont('SansBold',8.1);pdf.setFillColor(PAPER);pdf.drawString(xs[j]+5,y-14,txt)
y-=22
for j,row in enumerate(pg['table_rows']):
    if j==3:
        rule(y,color=INK)
    pdf.setFillColor(HexColor('#E9E7D9') if j%2==0 else PAPER);pdf.rect(M,y-20,BW,20,fill=1,stroke=0)
    for i,val in enumerate(row):
        pdf.setFont('SansBold' if i in (0,5) else 'Sans',9.0)
        pdf.setFillColor(GREEN if i==5 and val=='line' else INK)
        pdf.drawString(xs[i]+5,y-13,val)
    y-=20
y-=10
left=section(pg['sections'][1],M,y,CW,9.0,12.2)
right=section(pg['sections'][2],M+CW+G,y,CW,9.0,12.2)
y=min(left,right)-3
y=payoff(pg['payoff'],y);check(6,y);footer(6,'MODEL CHOICES  →  FUTURE EXPERIMENTS')
# 7: exact reconstruction and prior-art addendum
pg=s['pages'][6];y=header(pg);y=ptxt(pg['lead'],M,y,BW,size=10.3,leading=14)-7
y=figure(pg['figure'],M,y,BW,175);y=caption(pg['caption'],M,y-2,BW)-3
rule(y,color=INK);y-=8
left=section(pg['sections'][0],M,y,CW,10.0,13.2)
right=section(pg['sections'][1],M+CW+G,y,CW,10.0,13.2)
y=min(left,right)-4;rule(y);y-=8
y=section(pg['sections'][2],M,y,BW,10.0,13.5)
y=payoff(pg['payoff'],y)
y=research_links(pg,y-2)
check(7,y);footer(7,'TWO ENERGY HISTORIES  →  EXACT RADII')
# 8: exact energy extrema and renormalized eigenproblem
pg=s['pages'][7];y=header(pg);y=ptxt(pg['lead'],M,y,BW,size=10.3,leading=14)-7
y=figure(pg['figure'],M,y,BW,163);y=caption(pg['caption'],M,y-2,BW)-3
rule(y,color=INK);y-=8
left=section(pg['sections'][0],M,y,CW,9.5,12.1)
left=section(pg['sections'][1],M,left-3,CW,9.5,12.1)
right=section(pg['sections'][2],M+CW+G,y,CW,9.5,12.1)
right=section(pg['sections'][3],M+CW+G,right-3,CW,9.5,12.1)
y=min(left,right)-5;y=payoff(pg['payoff'],y);y=research_links(pg,y-2);check(8,y);footer(8,'MATRIX CONNECTION  →  OPEN QUESTIONS')
# 9: optional research appendix
pg=s['pages'][8];y=header(pg);y=ptxt(pg['lead'],M,y,BW,size=10.3,leading=14)-7
y=figure(pg['figure'],M,y,BW,180);y=caption(pg['caption'],M,y-2,BW)-3
rule(y,color=INK);y-=8
left=section(pg['sections'][0],M,y,CW,10.0,12.4)
right=section(pg['sections'][1],M+CW+G,y,CW,10.0,12.0)
y=min(left,right)-4;rule(y);y-=8
y=section(pg['sections'][2],M,y,BW,10.0,13.1)
y=payoff(pg['payoff'],y);y=research_links(pg,y-2);check(9,y);footer(9,'RESEARCH APPENDIX  →  CONVERGENT CORRECTIONS')
pdf.save()
doc=fitz.open(str(HERE/'paper.pdf'))
for page,fid,rect in figure_placements:
    src=fitz.open(str(HERE/'figures'/f'{fid}.pdf'))
    doc[page].show_pdf_page(fitz.Rect(*rect),src,0,overlay=True)
    src.close()
doc.save(str(HERE/'paper_final.pdf'),garbage=4,deflate=True)
doc.close()
os.replace(HERE/'paper_final.pdf',HERE/'paper.pdf')
print('Layout bottom residuals:',warnings)
if warnings: raise RuntimeError('Content too close to footer: '+str(warnings))
