#!/usr/bin/env python3
"""Matched-checker and all-available statistics. Explicit bands use midpoints."""
import argparse,csv,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FIELDS=['deck','active','matched_n','matched_average','matched_sample_sd','all_n','all_average','all_sample_sd']
def mid(s):
    a=s.split('–')
    return statistics.mean(map(float,a))
def rankings(ratings,out,inactive=('Hyperdrive',)):
    with Path(ratings).open() as f:
        rows=list(csv.DictReader(f))
    if not rows: raise ValueError('No valid ratings')
    decks=[x for x in rows[0] if x!='checker']
    shared=[r for r in rows if all(r[d] for d in decks)]
    def stats(rs,d):
        a=[mid(r[d]) for r in rs if r[d]]
        return len(a),f'{statistics.mean(a):.4f}' if a else '',f'{statistics.stdev(a):.4f}' if len(a)>1 else ''
    results=[]
    for d in decks:
        n,m,s=stats(shared,d); na,ma,sa=stats(rows,d)
        results.append(dict(deck=d,active=d not in inactive,matched_n=n,matched_average=m,matched_sample_sd=s,all_n=na,all_average=ma,all_sample_sd=sa))
    results.sort(key=lambda r:(not r['active'],-float(r['matched_average']) if r['matched_average'] else float('inf')))
    with Path(out).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader();w.writerows(results)
    print('Matched:',[r['checker'] for r in shared])
    return results
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ratings',default=ROOT/'additions/report/ratings.csv',type=Path)
    p.add_argument('--out',default=ROOT/'additions/report/rankings.csv',type=Path)
    p.add_argument('--inactive',nargs='*',default=['Hyperdrive'])
    args=p.parse_args()
    for r in rankings(args.ratings,args.out,args.inactive): print(r)
if __name__=='__main__': main()
