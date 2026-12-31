#!/usr/bin/env python3
"""Rebuild prepared inputs and verify the historical rating tables without network."""
import argparse, csv, json, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
E = ROOT / "evidence"
def run(*args):
    subprocess.run([sys.executable, *map(str,args)],cwd=E,check=True)
def equal(a,b):
    if a.read_bytes()!=b.read_bytes():
        raise AssertionError(f"Replay differs: {a.name} vs {b}")
def verify(work):
    work=Path(work).resolve()
    work.mkdir(parents=True,exist_ok=True)
    prep=work/"prepared"; output=work/"report"
    run("collection.py","prepare","--manifest","decks_all.csv","--out",prep)
    run("report.py","matrix","--prepared",prep,"--observations","additions/combined_observations.csv","--out",output)
    run("additions/rankings.py","--ratings",output/"ratings.csv","--out",output/"rankings.csv")
    for name in ("ratings.csv","rankings.csv","power_scores.csv","status_matrix.csv","REPORT.md"):
        equal(output/name,E/"additions/report"/name)
    # Check the immutable sample against regenerated inputs.
    sample=E/"samples/universal-computer"
    for p in sample.glob("*.json"):
        target=prep/"universal-computer"/("deck.json" if p.name=="deck.json" else "payloads/"+p.name)
        equal(target,p)
    with (E/"additions/combined_observations.csv").open() as f:
        observations=list(csv.DictReader(f))
    assert len(observations)==88
    assert sum(r["status"]=="valid" for r in observations)==70
    with (output/"rankings.csv").open() as f:
        ranks=list(csv.DictReader(f))
    assert all(r["matched_n"]=="10" for r in ranks)
    # Rebuild the revised matrix without replacing the frozen baseline.
    current=work/"prepared-current"; revised=work/"report-current"
    run("collection.py","prepare","--manifest","decks_current.csv","--out",current)
    for folder in prep.iterdir():
        if folder.is_dir() and folder.name!="golden-spiral":
            equal(folder/"deck.json",current/folder.name/"deck.json")
    old_hash=json.loads((prep/"golden-spiral/deck.json").read_text())["deck_sha256"]
    new_hash=json.loads((current/"golden-spiral/deck.json").read_text())["deck_sha256"]
    assert new_hash != old_hash
    rev=E/"revision_2026-12-31"
    with (rev/"combined_observations.csv").open() as f:
        updated=list(csv.DictReader(f))
    assert [r for r in updated if r["deck_id"]!="golden-spiral"] == [r for r in observations if r["deck_id"]!="golden-spiral"]
    assert len(updated)==86 and sum(r["status"]=="valid" for r in updated)==69
    with (rev/"observations.csv").open() as f:
        delta=list(csv.DictReader(f))
    assert len(delta)==13 and delta==[r for r in updated if r["deck_id"]=="golden-spiral"]
    old_gold={r["tool"]:r for r in observations if r["deck_id"]=="golden-spiral" and r["status"]=="valid"}
    new_gold={r["tool"]:r for r in delta if r["status"]=="valid"}
    assert len(new_gold)==9 and all((r["bracket_min"],r["bracket_max"])==(old_gold[k]["bracket_min"],old_gold[k]["bracket_max"]) for k,r in new_gold.items())
    run("report.py","matrix","--prepared",current,"--observations",rev/"combined_observations.csv","--out",revised)
    run("additions/rankings.py","--ratings",revised/"ratings.csv","--out",revised/"rankings.csv")
    for name in ("ratings.csv","rankings.csv","power_scores.csv","status_matrix.csv","REPORT.md"):
        equal(revised/name,rev/"report"/name)
    with (revised/"rankings.csv").open() as f:
        assert all(r["matched_n"]=="9" for r in csv.DictReader(f))
    # Reconstruct the primary analysis from the current reviewed corpus.
    latest=work/"report-study"; study=E/"current"
    with (study/"observations.csv").open() as f:
        final=list(csv.DictReader(f))
    with (study/"collection_observations.csv").open() as f:
        reviewed=list(csv.DictReader(f))
    keys={(r["tool"],r["deck_id"]) for r in reviewed}
    assert len(keys)==len(reviewed)
    assert final==[r for r in updated if (r["tool"],r["deck_id"]) not in keys]+reviewed
    assert len(final)==105 and sum(r["status"]=="valid" for r in final)==83
    assert sum(r["status"]=="floor_only" for r in final)==5
    run("report.py","matrix","--prepared",current,"--observations",study/"observations.csv","--out",latest)
    run("additions/rankings.py","--ratings",latest/"ratings.csv","--out",latest/"rankings.csv")
    run("current/floor_table.py","--observations",study/"observations.csv","--ratings",latest/"ratings.csv","--out",latest/"floor_scores.csv")
    for name in ("ratings.csv","rankings.csv","power_scores.csv","status_matrix.csv","floor_scores.csv","REPORT.md"):
        equal(latest/name,study/"report"/name)
    with (latest/"rankings.csv").open() as f:
        assert all(r["matched_n"]=="11" for r in csv.DictReader(f))
    run("-m","unittest","-v")
    print("PASS: 105 attempted pairs, 83 usable ratings, 11 matched checkers, 5 separately verified floor-only results; current and historical report files byte-identical; example inputs and regression tests pass.")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,help="Optional fresh output directory to retain rebuilt inputs and matrix")
    a=p.parse_args()
    if a.out:
        if a.out.exists(): p.error("--out must not exist")
        verify(a.out)
    else:
        with tempfile.TemporaryDirectory() as td: verify(td)
if __name__=="__main__": main()
