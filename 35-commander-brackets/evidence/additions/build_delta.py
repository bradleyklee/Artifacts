#!/usr/bin/env python3
"""Transcribe the observed 2026-12-31 additions, then join frozen original observations."""
import csv,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from report import FIELDS,load_prepared,writecsv
ROOT=Path(__file__).resolve().parents[1]
decks=load_prepared(ROOT/'prepared_all')
rows=[]
def row(tool,deck,lo,hi=None,*,count='',power='',unit='',floor='',strength='',estimate='',url='',notes='',status='valid'):
    d=decks[deck]; cmd=' | '.join(d['commanders'])
    if hi is None: hi=lo
    rows.append(dict.fromkeys(FIELDS,'')|dict(tool=tool,deck_id=deck,deck=d['name'],deck_sha256=d['deck_sha256'],expected_commander=cmd,observed_commander=cmd if status=='valid' else '',card_count=count,bracket_min=lo,bracket_max=hi,estimate=estimate,floor_reported=floor,strength_bracket=strength,power_value=power,power_unit=unit,status=status,observed_run='2026-12-31-additions',source=url,notes=notes))
c='complex-industries'; t='telefon-sothera'
row('edhpower',c,3,power=7.23,unit='reported /10',url='https://edhpowerlevel.com/',notes='607/1000; tipping T3; efficiency 7.82; playability 70.0%; exact expanded 100-line input; commander confirmed')
row('edhpower',t,4,power=7.39,unit='reported /10',url='https://edhpowerlevel.com/',notes='638/1000; tipping T3; efficiency 7.64; playability 68.3%; exact expanded 100-line input; recognized Shantotto alternate printing and scored its row')
row('scrycheck',c,3,power=6.5,unit='/10',floor='none',estimate='close to 4',url='https://scrycheck.com/deck/6080d67d33ad8e0b',notes='Explicit commander autocomplete and 99-card textarea; 6 combos; power cutoff 6.8')
row('scrycheck',t,4,power=7.3,unit='/10',floor='3',url='https://scrycheck.com/deck/095ff2b7ac10508e',notes='Explicit commander autocomplete; recognized alternate printing as Diabolic Intent; 20 combos')
row('salt',c,5,power=7.3,unit='/10',url='https://commandersalt.com/details/deck/14cf9f9191643e06b6e2b87b338078ae',notes='Live public Moxfield import; source expected unchanged; verdict Bracket 5 Unlimited; native power 7.3 Optimized; not the AI field-report quotation')
row('salt',t,3,power=6.5,unit='/10',url='https://commandersalt.com/details/deck/0c611d3cb95066e212f81a2f1be6dcb9',notes='Live public Moxfield import; resolved Diabolic Intent; salt 101.3; verdict B3, native power 6.5')
row('arcmind',c,3,power=7.7,unit='/10',floor='1',url='https://arcmind.cards/analysis?d=db396799e330',notes='Speed 8.3; consistency 5.9; interaction 5.4; resilience 5.7; win condition 8.7')
row('arcmind',t,4,power=7.9,unit='/10',floor='4',url='https://arcmind.cards/analysis?d=cbcd55362cbf',notes='Canonical input; speed 7.3; consistency 7.2; interaction 6.6; resilience 7.0; win condition 8.2')
for d in (c,t):
    row('edhcheck',d,'',status='no_result',url='https://edhcheck.com/',notes='Submitted list but no deck-specific result; public recent decks are not results.')
row('ratemydecks',c,2,count=100,power=7,unit='/10',url='https://ratemydecks.com/en',notes='Correct commander; verdict B2; 6 detected combos; do not confuse comparison card with deck verdict')
row('ratemydecks',t,3,count=100,power=8,unit='/10',url='https://ratemydecks.com/en',notes='Correct commander; canonical Diabolic Intent input')
row('podbalance',c,3,count=100,power=7,unit='approx old /10',floor='1–2',estimate='upper third',url='https://podbalance.gg/bracket-check#result',notes='High confidence; 6 combos; 0 GCs; tempo56 consistency47 interaction37 closing81 engine49')
row('podbalance',t,4,count=100,power=8,unit='approx old /10',floor='4',estimate='lower third',url='https://podbalance.gg/bracket-check#result',notes='Canonical re-run high confidence; tool says late two-card Requiem Monolith + Dawnsire, Sunstar Dreadnought sets B4; initial alias excluded one card')
row('powermeter',c,3,count=100,power=56,unit='/100',url='https://commanderpowermeter.com/analyze',notes='Execution56 cohesion36 backbone100; consistency10/10 interaction4/10 win speed10/10; 6 combo lines')
row('powermeter',t,4,power=74,unit='/100',url='https://commanderpowermeter.com/analyze',notes='Corrected canonical input; execution81 cohesion54 backbone100; consistency10/10 interaction6/10 win speed10/10. Initial incomplete result excluded Diabolic Intent; superseded.')
row('brackcheck',c,2,count=100,strength='2',url='https://brackcheck.com/deck',notes='No restriction; T6–7 estimate; 1000 simulated starts')
row('brackcheck',t,4,count=100,url='https://brackcheck.com/deck',notes='Corrected canonical input; 1000 starts; T6–7 estimated win window')
row('mtginsider',c,2,count=100,url='https://mtginsider.com/commander-bracket-calculator/',notes='No game changers; no combos found; optional pregame questionnaire left at default')
row('mtginsider',t,3,count=100,url='https://mtginsider.com/commander-bracket-calculator/',notes='Two game changers; explicit alternate title (Diabolic Intent) recognized; optional questionnaire defaults')
row('goodbuddies',c,1,2,count=100,power=273.7,unit='preliminary strength index',floor='1–2',estimate='band; Focused',url='https://goodbuddiesgames.com/checker/r/wop2h3ekst/',notes='9 tutors; demand413.3 efficiency6.62')
row('goodbuddies',t,3,count=100,floor='3',estimate='Focused',url='https://goodbuddiesgames.com/checker/r/4qqj2easmq/',notes='Canonical re-run; 2 game changers; no alias omission')
row('scrollvault',c,2,3,count=100,power=4.9,unit='/10',estimate='seam B2–B3 leans B2',url='https://scrollvault.net/tools/commander-bracket/',notes='Explicit band; ±0.6; first opponent ~T9 table ~T15; optimization 48/75; 8 tutors; 29 lands; 6 combo lines')
row('scrollvault',t,3,power=6.5,unit='/10',floor='3',estimate='B3 borderline upward B4; no explicit band',url='https://scrollvault.net/tools/commander-bracket/',notes='Canonical re-run; ±0.6; 20 combo lines; 6 tutors; first opponent ~T8 table ~T11. Explicit B3 status, not a seam band; tool classifies Requiem Monolith + Dawnsire as near-infinite, not true loop.')
row('edhoptimizer',c,2,count=100,url='https://edhoptimizer.com/mazo/local-ucs4mcxddd',notes='6 combos; correct commander; local session result')
row('edhoptimizer',t,4,count=100,url='https://edhoptimizer.com/mazo/local-85ce4rp7sk',notes='Recognized Shantotto alternate title as Diabolic Intent; health 67/100 is diagnosis not win rate; local result')
writecsv(ROOT/'additions/observations.csv',rows,FIELDS)
old=list(csv.DictReader(open(ROOT/'regression/observations.csv')))
writecsv(ROOT/'additions/combined_observations.csv',old+rows,FIELDS)
assert len(rows)==26 and sum(r['status']=='valid' for r in rows)==24
