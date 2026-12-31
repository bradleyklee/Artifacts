#!/usr/bin/env python3
"""Generate separate explicit floor columns; never infer floors from verdicts."""
import argparse,csv
from pathlib import Path
def floor_table(observations,ratings,out):
    with Path(ratings).open() as f:
        fields=next(csv.reader(f))
    with Path(observations).open() as f:
        rows=list(csv.DictReader(f))
    registry=Path(__file__).resolve().parents[1]/'registry.csv'
    with registry.open() as f:
        reg=list(csv.DictReader(f))
    lookup={(r['tool'],r['deck']):r['floor_reported'] for r in rows if r['status'] in ('valid','floor_only') and r['floor_reported']}
    table=[dict(checker=t['name'],**{d:lookup.get((t['id'],d),'') for d in fields[1:]}) for t in reg if any((t['id'],d) in lookup for d in fields[1:])]
    with Path(out).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(table)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--observations',required=True);p.add_argument('--ratings',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    floor_table(a.observations,a.ratings,a.out)
