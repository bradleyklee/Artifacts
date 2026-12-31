"""Transcribe the observed 2026-12-31 live regression; deterministic; no network."""
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/"regression"
decks=list(csv.DictReader((ROOT/"baseline/decks.csv").open()))
names={r["deck"]: r for r in decks}
ids={"Seedco":"seedco","Universal Computer":"universal-computer","Golden Spiral":"golden-spiral","Hyperdrive":"hyperdrive"}
short=["Seedco","Universal Computer","Golden Spiral","Hyperdrive"]
registry={r["id"]:r for r in csv.DictReader((ROOT/"registry.csv").open())}
def gethash(deck):
 return json.load((ROOT/"prepared_baseline"/ids[deck]/"deck.json").open())["deck_sha256"]
fields=['tool','deck_id','deck','deck_sha256','expected_commander','observed_commander','card_count','bracket_min','bracket_max','estimate','floor_reported','strength_bracket','power_value','power_unit','status','observed_run','source','notes']
def row(tool,d,blo='',bhi='',*,floor='',strength='',power='',unit='',count=100,status='valid',estimate='',notes='',url=None,commander=None,run='regression'):
 return dict(tool=tool,deck_id=ids[d],deck=d,deck_sha256=gethash(d),expected_commander=names[d]['commander'],observed_commander=names[d]['commander'] if commander is None else commander,card_count=count,bracket_min=blo,bracket_max=bhi or blo,estimate=estimate,floor_reported=floor,strength_bracket=strength,power_value=power,power_unit=unit,status=status,observed_run=run,source=url or registry[tool]['url'],notes=notes)
rows=[]
for r in csv.DictReader((ROOT/"baseline/all_observations.csv").open()):
 rows.append(row(r['tool'],r['deck'],r['bracket_min'],r['bracket_max'],floor=r['marker_min_original'],power=r['power_original'],unit='reported /10' if r['power_original'] else '',count=r['card_count'],status=r['status'],estimate=r['estimate'],notes=r['notes'],url=r['source'],commander=r['commander'],run='prior'))
# Previously observed Arcum metrics and interpretation.
by={(r['tool'],r['deck']):r for r in rows}
for k,floor,power,unit,strength in [('podbalance','1–2',7,'approx old /10',''),('powermeter','',48,'/100',''),('brackcheck','no restriction detected','','','2'),('mtginsider','','','',''),('goodbuddies','1–2',347.7,'preliminary strength index',''),('scrollvault','',4.9,'/10','')]:
 r=by[k,'Universal Computer'];r.update(floor_reported=floor,power_value=power,power_unit=unit,strength_bracket=strength)
# Arcum repeated in this regression: separate chronological attempts below.
data=[
('podbalance',[(4,'4',8,'lower third','tempo28 consistency50 interaction35 closing92 engine64; 13 combos; high confidence'),(4,'3',9,'upper third','tempo59 consistency61 interaction95 closing92 engine44; 9 combos; medium confidence'),(3,'1–2',6,'lower third','tempo31 consistency41 interaction20 closing83 engine39; 3 combos; high confidence')]),
('powermeter',[(4,'',73,'','speed8/10 interaction6/10 consistency10/10; execution75 cohesion58 backbone100; 10 combos'),(4,'',65,'','speed10/10 interaction6/10 consistency10/10; execution81 cohesion37 backbone100; 9 combos'),(4,'',73,'','speed10/10 interaction4/10 consistency10/10; execution65 cohesion63 backbone76; 3 combos')]),
('mtginsider',[(4,'','','provisional','2 GC; 1 possible combo: Gitrog + Dakmor; default intent unanswered'),(3,'','','suggested','1 GC; 0 possible combos'),(2,'','','tentative','0 GC; 0 possible combos')]),
('goodbuddies',[(4,'4',284.6,'Focused','17 tutors; card demand501.2; efficiency5.68/10; 4 early two-card combos'),(3,'3',352.7,'Optimized','9 tutors; card demand466.3; efficiency7.56/10'),(4,'4',220.1,'Focused','5 tutors; card demand394.5; efficiency5.58/10')]),
('scrollvault',[(3,'3',6.7,'firm','±0.6; 8 tutors; 36 lands; combo kill 23%; typically T11; first out T10 whole table T14; no 2-card combos'),(3,'3',6.9,'firm','±0.6; 7 tutors; 32 lands; first out T9 whole table T13; multi-piece combo potential'),(4,'4',7.5,'','±0.5; 5 tutors; 35 lands; combo kill 36% typically T9; first out T9 whole table T13; extra-turn loop')])]
for k,values in data:
 for d,v in zip([short[0],short[2],short[3]],values):
  b,fl,p,e,n=v
  unit={'podbalance':'approx old /10','powermeter':'/100','goodbuddies':'preliminary strength index','scrollvault':'/10'}.get(k,'')
  urls={'Seedco':'https://goodbuddiesgames.com/checker/r/wr895e6qpd/','Golden Spiral':'https://goodbuddiesgames.com/checker/r/zivwnnc7a5/','Hyperdrive':'https://goodbuddiesgames.com/checker/r/u2n4m2e52d/'}
  rows.append(row(k,d,b,floor=fl,power=p,unit=unit,estimate=e,notes=n,url=urls[d] if k=='goodbuddies' else None))
rows.extend([
 row('brackcheck','Seedco',4,floor='4',strength='3',notes='Estimated win window T6–7; 1000 starts 74% 2–4 lands, third drop 87%, fourth 69.8%, colors by T4 67%, combo pieces by T7 3%',url='https://brackcheck.com/deck'),
 row('brackcheck','Golden Spiral',count='',status='no_result',commander='',notes='100-card payload verified; analysis remained pending on two attempts; no scored result',url='https://brackcheck.com/'),
 row('brackcheck','Hyperdrive',3,floor='no restriction detected',strength='3',notes='Estimated window T7–8; 1000 starts 73.1% 2–4 lands, third drop 85.6%, fourth 67.5%, colors by T4 79%; Magistrate Scepter intent default',url='https://brackcheck.com/deck')
])
for d,b,c,g in [(short[0],3,3,2),(short[2],3,3,1),(short[3],1,2,0)]:
 rows.append(row('playgroup',d,b,c,count='',status='partial',estimate='rough band',notes=f'Combo detection unavailable; {g} Game Changers; excluded from valid matrix'))
for d,b,g in [(short[0],3,2),(short[1],2,0),(short[2],3,1),(short[3],2,0)]:
 rows.append(row('iluro',d,b,count='',status='partial',commander='',estimate='provisional',notes=f'{g} Game Changers; external Scryfall/Spellbook analysis error. Commander field correct but result identity not independently verified; excluded'))
opt=[(4,'v5wy5tokyu',13,51,41,85,61),(2,'5o4u6nq6gh',2,45,76,87,57),(3,'rwc9lkqcvc',9,50,80,78,25),(4,'0cdcevhl8i',3,55,36,81,74)]
for d,(b,i,c,sp,inter,res,cl) in zip(short,opt):
 rows.append(row('edhoptimizer',d,b,notes=f'{c} combo lines; speed {sp}, interaction {inter}, resilience {res}, closing {cl}; 6000-game simulator advertised; these are tool indices, not observed win rates',url=f'https://edhoptimizer.com/mazo/local-{i}'))
# Validate unique matrix records.
assert len(rows)==62, len(rows)
assert len({(r['deck_id'],r['tool']) for r in rows})==len(rows)
assert sum(r['status']=='valid' for r in rows)==46
def write(path,rows,fields=fields):
 with path.open("w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
write(out/"observations.csv",rows)
# Repeat evidence: same bracket and scalar fields where available. No claim about unobserved fields.
repeats=[]
for d,p,b in [(short[0],7.64,4),(short[1],7.57,3),(short[2],7.50,3),(short[3],6.85,3)]:
 repeats.append(dict(tool='edhpower',deck=d,prior_bracket=str(b),repeat_bracket=str(b),prior_scalar=str(p),repeat_scalar=str(p),status='matched',note='Expanded 100-line URL; matching commander; exact power score'))
for k,b,p,n in [('podbalance','3',7,'upper third; same five axes: 61,29,96,73,22'),('powermeter','3',48,'same Power Score; win speed 10/10'),('mtginsider','2','','zero possible combos again'),('goodbuddies','1–2',347.7,'same strength index and efficiency 8.47; new local result link'),('scrollvault','2–3',4.9,'leans 2; same uncertainty 0.6; first out T11'),('playgroup','1–2','','combo service unavailable again; partial, not success')]:
 repeats.append(dict(tool=k,deck=short[1],prior_bracket=b,repeat_bracket=b,prior_scalar=str(p),repeat_scalar=str(p),status='partial' if k=='playgroup' else 'matched',note=n))
repeats.extend([dict(tool='brackcheck',deck=short[2],prior_bracket='',repeat_bracket='',prior_scalar='',repeat_scalar='',status='no_result',note='Second attempt also remained pending'),dict(tool='iluro',deck=short[1],prior_bracket='2 provisional',repeat_bracket='2 provisional',prior_scalar='',repeat_scalar='',status='partial',note='Retry using plain list plus separate commander; same external analysis error')])
write(out/"repeat_tests.csv",repeats,list(repeats[0]))
