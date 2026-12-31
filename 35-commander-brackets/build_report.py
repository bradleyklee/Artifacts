#!/usr/bin/env python3
"""Generate the proposal PDF from the reviewed observation matrix. No online calls."""
import csv, math, sys
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle, Spacer, KeepTogether, SimpleDocTemplate, PageBreak, Flowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'evidence'
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'Commander_Bracket_Proposal.pdf'
fontbase=Path('/usr/share/fonts/truetype/dejavu')
for n,f in [('body','DejaVuSans.ttf'),('body-bold','DejaVuSans-Bold.ttf'),('body-italic','DejaVuSans-Oblique.ttf'),('display','DejaVuSerif-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(n,str(fontbase/f)))
pdfmetrics.registerFontFamily('body',normal='body',bold='body-bold',italic='body-italic',boldItalic='body-bold')
INK=HexColor('#162D2D'); TEXT=HexColor('#263A3E'); GRAY=HexColor('#5F7174'); PALE=HexColor('#EDF3F1'); LINE=HexColor('#D5E1DE'); TEAL=HexColor('#236D65'); GOLD=HexColor('#B77B22'); W=516

def sty(name, size, leading, color=TEXT, font='body', **kw):
    return ParagraphStyle(name,fontName=font,fontSize=size,leading=leading,textColor=color,**kw)
styles={
  'kicker':sty('kicker',9,13,TEAL,'body-bold',spaceAfter=6),
  'title':sty('title',27,32,INK,'display',spaceAfter=10),
  'h1':sty('h1',22,27,INK,'display',spaceAfter=10),
  'h2':sty('h2',12.5,16,INK,'body-bold',spaceBefore=8,spaceAfter=4),
  'p':sty('p',9.6,13.8,TEXT,spaceAfter=6),
  'small':sty('small',8.3,11.6,GRAY,spaceAfter=5),
  'cell':sty('cell',8.1,11,TEXT),
  'cellsmall':sty('cellsmall',7.5,10,TEXT),
  'head':sty('head',8.2,11,white,'body-bold'),
  'call':sty('call',9.7,13.8,INK,'body-bold',spaceAfter=0),
  'eq':sty('eq',10,15,TEAL,'body-bold',spaceAfter=4),
}
story=[]
def p(s,style='p'): return Paragraph(s,styles[style])
def add(s,style='p'): story.append(p(s,style))
def heading(k,title):
    add(k,'kicker');add(title,'h1')
def h(s):add(s,'h2')
def link(label,url): return f'<link href="{escape(url)}" color="#236D65"><u>{escape(label)}</u></link>'
def table(rows,widths,number_cols=(),header=True,small=False,highlight=False,extra=None):
    data=[]
    for i,row in enumerate(rows):
        data.append([p(str(v),'head' if header and i==0 else ('cellsmall' if small else 'cell')) for v in row])
    t=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1 if header else 0)
    ts=[('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),3.6),('BOTTOMPADDING',(0,0),(-1,-1),3.6),('LINEBELOW',(0,0),(-1,-1),.4,LINE)]
    if header: ts += [('BACKGROUND',(0,0),(-1,0),INK)]
    for i in range(1 if header else 0,len(rows)):
        if i%2==0:ts += [('BACKGROUND',(0,i),(-1,i),PALE)]
    if extra:ts+=extra
    t.setStyle(TableStyle(ts));story.append(t);story.append(Spacer(1,7))
def call(s):
    t=Table([[p(s,'call')]],colWidths=[W],hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('BOX',(0,0),(-1,-1),.5,LINE),('LINEBEFORE',(0,0),(0,0),3,TEAL),('LEFTPADDING',(0,0),(-1,-1),11),('RIGHTPADDING',(0,0),(-1,-1),11),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]))
    story.append(t);story.append(Spacer(1,8))
def page():story.append(PageBreak())
def read(file):return list(csv.DictReader(open(DATA/file,encoding='utf-8')))
ratings=read('current/report/ratings.csv'); rankings=read('current/report/rankings.csv')
registry=read('registry.csv'); byname={r['name']:r for r in registry}
observations=read('current/observations.csv'); valid=sum(r['status']=='valid' for r in observations); floor_only=sum(r['status']=='floor_only' for r in observations); matched=sum(all(r[d] for d in r if d!='checker') for r in ratings)
decks=['Seedco','Telefon Sothera','Golden Spiral','Complex Industries','Universal Computer','Hyperdrive']
rank={r['deck']:r for r in rankings}
manifest={r['deck']:r for r in read('decks_current.csv')}
# Page 1: thesis and primary evidence.
add('COMMANDER RESEARCH NOTE  /  DECEMBER 31, 2026','kicker')
add('A statistical standard<br/>for Commander brackets','title')
add('A reproducible comparison of online ratings, and a proposal for an international reference library and local game-store meta tools.')
call('The problem: neither a rules floor nor the earliest possible or average win turn measures actual strength. Brackets should be calibrated to four-player performance; turn expectations and other deck features should inform the prediction, not define the rank.')
h('1  |  Bracket ratings')
rows=[['Checker','Seedco','Telefon<br/>Sothera','Golden<br/>Spiral','Complex<br/>Industries','Universal<br/>Computer','Hyperdrive<br/>(archived)']]
for r in ratings:
    vals=[(r[d] or '—').replace('–','-') for d in decks]
    rows.append([link(r['checker'],byname[r['checker']]['url']),*vals])
for label,key in [('Matched mean','matched_average'),('Matched SD','matched_sample_sd'),('All usable mean','all_average'),('All usable SD','all_sample_sd'),('Usable ratings (n)','all_n')]:
    rows.append([f'<b>{label}</b>',*[f'<b>{float(rank[d][key]):.2f}</b>' if key!='all_n' else rank[d][key] for d in decks]])
table(rows,[115,55,66,64,72,72,72],small=True,extra=[('LINEABOVE',(0,len(ratings)+1),(-1,len(ratings)+1),1,TEAL),('BACKGROUND',(0,len(ratings)+1),(-1,len(ratings)+2),HexColor('#DDECE7'))])
add(f'{matched} matched checkers: comparable across all six decks. Explicit ranges use midpoints only for summary statistics; SD is the sample dispersion across tools, not uncertainty about win probability. A dash denotes no validated rating. Explicit floor-only results (Manaforge) are reported separately in the data. Hyperdrive is historical.','small')
add(f'Observed extremes: Complex Industries ranges from 1-2 to 5; Universal Computer is rated {float(rank["Universal Computer"]["matched_average"]):.2f} on average by the matched panel, despite its owner’s reported turn-five combo target with mulligans. This motivates validation rather than proving an error.','small')
# Page 2
page(); heading('2  |  DATA AND LINKS','How to repeat the comparison')
add('Six frozen 100-card decklists, including their commanders, define the sample. The five active lists and one historical list illustrate a range of strategies, not a representative population. Results are transcribed from reviewed checker outputs and tied to exact input hashes and source links.')
h('Deck sources')
deckrows=[['Deck','Commander','Status']]
for d in decks:
    m=manifest[d];deckrows.append([link(d,m['source']),escape(m['commander']),'Archived' if d=='Hyperdrive' else 'Active'])
table(deckrows,[142,300,74],small=True)
h('Checker directory')
add(f'The linked names in the main rating table open the {len(ratings)} services that produced at least one validated rating. Other tools may provide floors, partial results, or supporting evidence rather than usable bracket verdicts.','small')
others=[r for r in registry if r['name'] not in byname.keys() or r['name'] not in {x['checker'] for x in ratings}]
# two columns, each tool is a separate link and description.
cells=[]
labels={'playgroup':'Partial: combo detection unavailable','draftsim':'No verified result','managrove':'Blocked by verification','deckcheck':'Account / credit route','arcane_foundry':'Account route','arcane_tutor':'Navigation timeout','deckflow':'Discovered; unverified','iluro':'Partial: external-analysis error','manaforge':'Five verified auto floors; kept separate','spellbook':'Combo evidence, not ranking','moxfield':'Native display; not independent'}
for r in others:
    cells.append(link(r['name'],r['url'])+'<br/><font color="#5F7174">'+escape(labels.get(r['id'],r['evidence']))+'</font>')
directory=[['Additional service','Additional service']]
for i in range(0,len(cells),2):directory.append([cells[i],cells[i+1] if i+1<len(cells) else ''])
table(directory,[258,258],small=True)
h('Collection protocol')
add('Normalize printing aliases and remove sideboards; verify commander identity and card count where exposed; generate checker-specific text or encoded URL. Reject wrong-commander, incomplete, blocked or no-result attempts. Preserve deck hashes, dates, native scores, and rule floors as separate fields. CommanderSalt uses a mutable source URL; the local Python browser adapters have not all been tested end-to-end. Live browser results were manually reviewed.','small')
add(f'Coverage: {valid} usable verdicts out of {len(observations)} attempted tool-deck pairs; {matched} complete checker rows. {floor_only} explicit Manaforge floors are preserved separately. Missing, partial, stale, wrong-commander and rate-limited results are excluded. No multiplayer outcome data were collected.','small')
# Page 3
page();heading('3  |  MATHEMATICAL MODEL','From turn clocks to performance')
h('Why a floor and a mean are insufficient')
add('A card-based floor measures eligibility under a policy. It cannot measure synergy, redundancy, pilot skill, disruption resilience or how many opponents a win condition defeats. A four-player game is not six independent duels: a global drain or combo can eliminate the table while a single-target deck must repeat its work.')
add('A fastest-possible win (a lower bound on win turns) may require an exceptionally rare draw; it does not measure how often the deck reaches that line under real mulligans or with protection. A mean turn-to-win is also insufficient. Two hypothetical goldfish distributions can share a mean of turn 5: one always wins on turn 5; the other wins on turn 3 half the time and turn 7 half the time. They have different chances to win before turn 4. A goldfish ignores interaction; losses and non-wins cannot simply be deleted from an observed turn-clock distribution. Record time-to-attempt, resolution, and four-player outcome separately; treat unfinished games as censored, with losses as competing outcomes.')
h('The estimand and posterior')
add('For deck d, define q(d) as its expected share of victories in a standard randomized four-player pod, over fixed distributions of three opponents, pilots, seats, mulligan policy, and other agreed conditions. For equal-strength decks under symmetric conditions the baseline is 1/4. Count draws by an explicit rule or model them separately. A deck’s rank is relative to the reference distribution, not a universal probability against every possible roster.')
add('Illustrative inference: for n independent, comparable decisive games and w wins, q | data ~ Beta(a+w, b+n-w), with a weak prior such as Beta(1,3) centered at 25%. Actual repeated pods have dependent outcomes, unequal opponents and pilot effects, so use clustered uncertainty or a four-way likelihood. One possible model assigns each deck a latent strength s and gives deck i probability exp(s_i) / sum_j exp(s_j) of winning, with seat, pilot and interaction terms if validated. This model is a starting approximation, not a proven game simulator.')
add('Cheap predictive features: checker scores, detected combo lines, expected and quantile turns to attempt or win, tutor and protection density, and interaction-aware simulations with explicit mulligans. Let x(d) denote these features; fit a prior/predictive model for s(d) from reference outcomes, then update the posterior with observed games. Include missing and correlated checker features explicitly. A deck never seen in a game receives a provisional model estimate with wider uncertainty.')
h('Finite-sample uncertainty')
add('At true q = 0.25, the simple binomial standard error is sqrt(0.25 × 0.75 / n). For 32 appearances it is 7.7 percentage points; at 100 appearances it is 4.3 points. Approximate 95% half-widths are 15.0 and 8.5 points. About 289 independent appearances are needed for a 5-point half-width. Heterogeneity and dependent games generally widen uncertainty. The five active decks cannot calibrate a population.')
call('Checker agreement is not ground truth. Means treat ordinal brackets as evenly spaced; ranges are approximated by midpoints, and tools share card databases and combo heuristics. Their SD measures disagreement, not independent measurement error. Validate against held-out four-player outcomes.')
# Page 4
page();heading('4  |  STANDARD AND LOCAL META','A common ruler, not a forced histogram')
h('International reference scale')
add('Wizards of the Coast (WotC) can curate and version a standard library of legal, representative decks: commanders, budgets, archetypes, regions, card pools, and known corner cases. Avoid a sample dominated by self-labeled power users or clones. Reserve decks, pilots and time periods for validation. Randomize seats, opponents and pilots across pods; use a balanced scheduling design, consistent mulligans, and a transparent outcome ledger.')
add('Sort a curated reference sample by posterior expected performance q. Convert rank to an empirical percentile u; for example, for N unique reference items use midranks u = (rank - 0.5)/N. Define z = inverse-normal-CDF(u). This creates a Gaussian-calibrated <b>reference scale by construction</b>, without claiming that physical win rates follow a Gaussian. Pin the cutoffs and reference version, and assign future decks by their performance relative to that library, not by re-ranking the new submissions.')
class Bell(Flowable):
    def __init__(self):Flowable.__init__(self);self.width=W;self.height=112
    def draw(self):
        c=self.canv; left=18; right=W-18; y=29; H=66; 
        def xx(z):return left+(z+3.5)/7*(right-left)
        def fy(z):return y+H*math.exp(-z*z/2)
        bounds=[-3.5,-2,-1,1,2,3.5]; cs=['#B8C5C1','#98BDB1','#377E72','#98BDB1','#B8C5C1']
        for i in range(5):
            a,b=bounds[i:i+2];path=c.beginPath();path.moveTo(xx(a),y)
            for j in range(61):
                z=a+(b-a)*j/60;path.lineTo(xx(z),fy(z))
            path.lineTo(xx(b),y);path.close();c.setFillColor(HexColor(cs[i]));c.drawPath(path,stroke=0,fill=1)
        c.setStrokeColor(INK);c.setLineWidth(.8);c.line(left,y,right,y)
        for z in [-2,-1,1,2]:
            c.setStrokeColor(TEAL);c.line(xx(z),y,xx(z),fy(z));c.setFont('body',8);c.setFillColor(GRAY);c.drawCentredString(xx(z),y-10,str(z))
        for i,zz in enumerate([-2.75,-1.5,0,1.5,2.75]):
            c.setFont('body-bold',9);c.setFillColor(white if i==2 else INK);c.drawCentredString(xx(zz),y+min(30,fy(zz)-y-1) if i in (1,2,3) else y+8, f'B{i+1}')
            c.setFillColor(TEXT);c.setFont('body',8);c.drawCentredString(xx(zz),9,['2.28%','13.59%','68.27%','13.59%','2.28%'][i])
story.append(Bell())
add('Illustrative cutoffs: z = -2, -1, +1, +2; theoretical masses shown. Tails are rare, not impossible. In a small finite library a tail may contain zero items; choose and publish tie rules. The target is a design choice, not an inference from this six-deck collection.','small')
h('What the standard returns')
add('Public deck input → canonical list → model features → posterior q and reference percentile → bracket probabilities and interval. Publish the official rule floor separately, and display a warning if the desired game-intent bracket conflicts with that floor. Keep a fixed calibration version, benchmark missingness and prediction error, and periodically revalidate as cards and rules change.')
h('What a local game store (LGS) does')
add('Maintain an opt-in roster of active deck versions; attach fixed standard ratings and separately collect local actual performance. Keep the count of unique decks separate from attendance-weighted demand. Show bracket deficits or excesses against an agreed target, not an enforced quota. For example, a 40-deck roster under the illustrated target expects roughly 1 / 5 / 27 / 5 / 1 across brackets (rounded independently). Invite players to build for shortages and allocate tables according to attendance, not just inventory. Avoid re-binning the roster to force a Gaussian; that would hide the meta imbalance. Store local results separately and share only opt-in aggregated data.')
# Page 5
page();heading('5  |  IMPLEMENTATION & COST','What it costs to establish the ruler')
add('Planning scenarios, not quotations. All costs in USD, using assumed loaded engineering labor of $100/hour, paid pilot time of $25/player-hour, and 75-minute four-player games. Existing opt-in games reduce direct spending but not participants’ time or measurement overhead. No actual provider price or WotC internal budget is assumed.')
h('WotC or independent standards consortium')
table([['Workstream','Pilot: 120 decks','Expanded: 500 decks'],
       ['Target exposures per deck','32','100'],
       ['Four-player games','960','12,500'],
       ['Player-hours (5 per game)','4,800','62,500'],
       ['Paid playtesting at $25/hour','$120,000','$1,562,500'],
       ['Engineering / analytics','600–1,200 h: $60–120k','2,000–4,000 h: $200–400k'],
       ['Infra, QA & administration','$5–15k','$40–100k'],
       ['<b>Illustrative direct total</b>','<b>$185–255k</b>','<b>$1.80–2.06M</b>']],[202,157,157],extra=[('BACKGROUND',(0,8),(-1,8),HexColor('#DDECE7'))])
add('Exposure arithmetic: games = decks × appearances / 4. If all playtesting is volunteered, direct pilot spending falls to $65–135k and expanded spending to $240–500k, under these same assumptions; participant time remains. Pilot sampling tests feasibility, not precise ranks. A production standard would likely need additional repeats, validation, pilot diversity, physical cards or proxies, and maintenance. These ranges exclude licensing, card procurement, major simulator development and contingency.','small')
h('Local store deployment')
table([['Item','Illustrative cost'],['Initial setup and training (8–20 staff hours × $25–50)','$200–1,000 once'],['Administration (1–3 hours/week × $25–50)','$25–150/week'],['Hosting, assuming a shared standard API or simple roster','$0–50/month']],[360,156],small=True)
add('Example: 40 active decks and ten four-player games each week yield 40 deck-appearances/week. With perfectly even attendance that averages one appearance per deck per week; actual attendance is uneven. Reuse ordinary play events rather than paying for all games. A store should report wide uncertainty for sparse results, not invent precision.')
h('Recommended sequence')
add('First, publish a reference manifest, test protocol, baseline checker corpus and open evaluation API. Second, run a small paid or opt-in controlled pod pilot. Third, compare rule floors, turn features and learned estimates on held-out games; only then set stable international percentiles. Fourth, distribute a lightweight LGS roster and opt-in outcome logger. Simulation may reduce marginal cost but requires a validated rules engine and decision policies; budget compute separately from engine development.')
h('Reproduction')
add('The accompanying repository includes frozen decklists, manifests, transcribed observations, example checker inputs and scripts. Run python3 reproduce.py from the artifact directory to regenerate and verify the rating, floor and native-score tables. Ten offline regression tests pass. The PDF is generated from the same rating CSV, not retyped scores. No external tool endorsements or affiliations are implied.','small')

def footer(c,doc):
    c.saveState();c.setStrokeColor(LINE);c.line(48,42,564,42)
    c.setFont('body',8);c.setFillColor(GRAY);c.drawString(48,29,'COMMANDER BRACKET STANDARD  |  PROPOSAL / NOT AN OFFICIAL WOTC POLICY')
    c.drawRightString(564,29,f'{doc.page}');c.restoreState()

doc=SimpleDocTemplate(str(OUT),pagesize=letter,leftMargin=48,rightMargin=48,topMargin=38,bottomMargin=49,title='A statistical standard for Commander brackets',author='Majisto collection - research proposal',allowSplitting=1)
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
