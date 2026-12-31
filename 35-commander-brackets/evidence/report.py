#!/usr/bin/env python3
"""Build a reproducible matrix from reviewed observations and frozen inputs."""
import argparse,csv,json,collections
from pathlib import Path
from collection import ROOT,REG,read_json
FIELDS=['tool','deck_id','deck','deck_sha256','expected_commander','observed_commander','card_count','bracket_min','bracket_max','estimate','floor_reported','strength_bracket','power_value','power_unit','status','observed_run','source','notes']
def writecsv(path,rows,fields):
    with Path(path).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def load_prepared(path):
    path=Path(path)
    ids=read_json(path/'manifest.json')['decks']
    return {d:read_json(path/d/'deck.json') for d in ids}
def bracket(r):
    if r is None: return ''
    if r['status']!='valid': return ''
    return r['bracket_min'] if r['bracket_min']==r['bracket_max'] else r['bracket_min']+'–'+r['bracket_max']
def validate(r,d):
    if r['deck_sha256']!=d['deck_sha256']: raise ValueError(f"Stale deck hash: {r['tool']}/{d['id']}")
    expected=' | '.join(d['commanders'])
    if r['expected_commander']!=expected: raise ValueError(f"Expected commander mismatch: {r['tool']}/{d['id']}")
    if r['status']=='floor_only':
        if r['observed_commander']!=expected or (r['card_count'] and int(r['card_count'])!=100): raise ValueError(f"Incorrect floor result identity: {r['tool']}/{d['id']}")
        if not 1<=int(r['floor_reported'])<=5: raise ValueError('Invalid floor')
    if r['status']=='valid':
        if r['observed_commander']!=expected: raise ValueError(f"Incorrect result commander: {r['tool']}/{d['id']}")
        if r['card_count'] and int(r['card_count'])!=100: raise ValueError(f"Incorrect result card count: {r['tool']}/{d['id']}")
        lo,hi=int(r['bracket_min']),int(r['bracket_max'])
        if not 1<=lo<=hi<=5: raise ValueError(f"Invalid bracket band: {r['tool']}/{d['id']}")
def review(prepared,results,out):
    decks=load_prepared(prepared); results=Path(results); rows=[]
    for path in sorted(results.glob('*/*/receipt.json')):
        x=read_json(path); d=decks[x['deck']]
        if x['deck_sha256']!=d['deck_sha256']: raise ValueError(f"Stale run receipt: {path}")
        rows.append(dict.fromkeys(FIELDS,'')|dict(tool=x['tool'],deck_id=d['id'],deck=d['name'],deck_sha256=d['deck_sha256'],expected_commander=' | '.join(d['commanders']),status=x['status'],observed_run=results.name,source=x.get('result_url',REG[x['tool']]['url']),notes=f"{path.parent/'visible_text.txt'}; {x.get('reason','')}"))
    if not rows: raise ValueError("No receipts found")
    out=Path(out)
    if out.exists(): raise ValueError("Review output already exists")
    writecsv(out,rows,FIELDS)
def matrix(prepared,observations,out):
    decks=load_prepared(prepared); out=Path(out)
    if out.exists():raise ValueError("Use a new output directory")
    with Path(observations).open() as f: rows=list(csv.DictReader(f))
    indexed={}
    for r in rows:
        if r['tool'] not in REG or r['deck_id'] not in decks: raise ValueError("Unknown tool or deck")
        validate(r,decks[r['deck_id']])
        k=r['tool'],r['deck_id']
        if k in indexed: raise ValueError(f"Duplicate {k}: choose one observation per tool/deck/revision, keep repeat logs separately")
        indexed[k]=r
    out.mkdir()
    tools=[k for k in REG if any((k,d) in indexed for d in decks)]
    names={d:decks[d]['name'] for d in decks}
    if len(set(names.values()))!=len(names): raise ValueError("Deck names must be unique for the wide table")
    labels=['checker',*names.values()]
    rating=[]; status=[]; powers=[]
    for t in tools:
        rating.append({'checker':REG[t]['name'],**{n:bracket(indexed.get((t,d))) for d,n in names.items()}})
        status.append({'checker':REG[t]['name'],**{n:indexed.get((t,d),{}).get('status','not_attempted') for d,n in names.items()}})
        powers.append({'checker':REG[t]['name'],**{n:(r['power_value']+' '+r['power_unit']).strip() if (r:=indexed.get((t,d))) and r['status']=='valid' and r['power_value'] else '' for d,n in names.items()}})
    writecsv(out/'ratings.csv',[r for r in rating if any(v for k,v in r.items() if k!='checker')],labels);writecsv(out/'status_matrix.csv',status,labels);writecsv(out/'power_scores.csv',[r for r in powers if any(v for k,v in r.items() if k!='checker')],labels)
    counts={n:sum(bool(bracket(indexed.get((t,d)))) for t in tools) for d,n in names.items()}
    stats=collections.Counter(r['status'] for r in rows)
    completed=sum(all(bracket(indexed.get((t,d))) for d in decks) for t in tools)
    def md_table(rows,headers):
        return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(str(r.get(h,'')) or '—' for h in headers)+' |' for r in rows)
    selected=[r for r in rating if any(v for k,v in r.items() if k!='checker')]
    text=f"# Commander checker ratings — {len(decks)}-deck regression\n\n"
    text+=f"{stats['valid']} usable tool–deck ratings; {completed} complete checker rows. {len(rows)} unique attempted tool–deck pairs.\n\n"
    text+=md_table(selected+[{'checker':'**Usable ratings**',**counts}],labels)
    text+="\n\n## Native scores (not a common scale)\n\n"+md_table([r for r in powers if any(v for k,v in r.items() if k!='checker')],labels)
    text+="\n\n## Coverage and failures\n\n"+md_table(status,labels)
    text+="\n\nCounts: "+", ".join(f"{k}: {v}" for k,v in sorted(stats.items()))
    text+="\n\nBlank ratings are not zeros. Bracket ranges remain ranges. Prior observations are retained in the same frozen-deck snapshot; repeat tests are stored separately. Unreported card counts are blank, not assumed to have been verified. Wrong-commander, partial, error, no-result and blocked attempts are not ratings. Native scores across tools are not interchangeable. View observations.csv for floor, estimate, notes, provenance and exact deck hash.\n"
    (out/'REPORT.md').write_text(text)
    return counts,stats,completed
def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('review');a.add_argument('--prepared',required=True);a.add_argument('--results',required=True);a.add_argument('--out',required=True)
    a=sub.add_parser('matrix');a.add_argument('--prepared',required=True);a.add_argument('--observations',required=True);a.add_argument('--out',required=True)
    a=p.parse_args()
    if a.command=='review':review(a.prepared,a.results,a.out)
    else:print(matrix(a.prepared,a.observations,a.out))
if __name__=='__main__':main()
