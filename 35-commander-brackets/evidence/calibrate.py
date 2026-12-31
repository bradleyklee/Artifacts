#!/usr/bin/env python3
"""Empirical inverse-normal mapping, NOT a learned win probability."""
import argparse,csv,statistics,math
from collections import defaultdict
from statistics import NormalDist
def zscore(x,refs):
    # Midrank, smoothed to avoid infinities beyond the observed range.
    n=len(refs)
    return NormalDist().inv_cdf((sum(r<x for r in refs)+0.5*sum(r==x for r in refs)+0.5)/(n+1))
def bracket(z):
    return 1+sum(z>=cut for cut in [-2,-1,1,2])
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations",help="CSV tool,deck,metric,value,direction,status")
    p.add_argument("references",help="One reference deck ID per line")
    p.add_argument("--min-reference",type=int,default=30)
    args=p.parse_args()
    refs={x.strip() for x in open(args.references) if x.strip() and not x.startswith("#")}
    groups=defaultdict(dict)
    for row in csv.DictReader(open(args.observations)):
        if row["status"]!="approved": continue
        if row["direction"] not in ("higher","lower"): raise ValueError("direction must be higher or lower")
        key=(row["tool"],row["metric"],row["direction"]);deck=row["deck"]
        if deck in groups[key]: raise ValueError("Duplicate observation: "+str((key,deck)))
        value=float(row["value"])
        if not math.isfinite(value): raise ValueError("Nonfinite metric")
        groups[key][deck]=value if row["direction"]=="higher" else -value
    print("tool,metric,deck,n_reference,z,provisional_bracket")
    for (tool,metric,direction),data in sorted(groups.items()):
        for deck,x in sorted(data.items()):
            if deck in refs: continue
            values=[v for d,v in data.items() if d in refs]
            if len(values)<args.min_reference: continue
            z=zscore(x,values)
            print(f"{tool},{metric},{deck},{len(values)},{z:.6f},{bracket(z)}")
if __name__=="__main__": main()
