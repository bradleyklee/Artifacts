#!/usr/bin/env python3
"""Frozen-input collection. No network activity unless run --submit is explicit."""
from __future__ import annotations
import argparse, collections, csv, hashlib, json, re, sys, time
from pathlib import Path
from urllib.parse import urlencode
ROOT = Path(__file__).resolve().parent
with (ROOT/"registry.csv").open() as registry_file:
    REG = {r["id"]:r for r in csv.DictReader(registry_file)}
def read_json(p): return json.loads(Path(p).read_text())
def write_json(p,obj):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n")
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
def normalize(text, commanders=()):
    sections={"main":collections.Counter(),"commander":collections.Counter()}
    section="main"; tagged=[]
    for lineno,raw in enumerate(text.splitlines(),1):
        ln=raw.strip()
        if not ln: continue
        header=re.sub(r"^//\s*","",ln).strip().rstrip(":").lower()
        if header in ("commander","commanders"): section="commander"; continue
        if header in ("deck","main","mainboard","main deck"): section="main"; continue
        if header in ("sideboard","maybeboard","maybe board","companion","companions","tokens","considering"): section="skip"; continue
        if ln.startswith("//") or ln.startswith("#"): continue
        if section=="skip": continue
        m=re.fullmatch(r"(\d+)x?\s+(.+)",ln)
        if not m: raise ValueError(f"Unrecognized line {lineno}: {raw}")
        n=int(m[1]); name=m[2]
        if n<1: raise ValueError(f"Nonpositive quantity: {raw}")
        name=re.split(r"\s+#",name,1)[0]
        is_commander=bool(re.search(r"\*CMDR\*|\[Commander\]",name,re.I))
        name=re.sub(r"\s*\*(?:F|E|CMDR)\*|\s*\[Commander\]","",name,flags=re.I).strip()
        name=re.sub(r"\s+\([A-Za-z0-9]{2,8}\)\s+[A-Za-z0-9★☆-]+$","",name).strip()
        if not name: raise ValueError(f"Missing card name: {raw}")
        # Verified Moxfield alternate-title aliases, not fuzzy substitutions.
        name={"Shantotto's Coercion":"Diabolic Intent","Vana'diel Adventurers":"Laboratory Maniac","Wild Rose Rebellion":"Counterspell"}.get(name,name)
        target="commander" if is_commander else section
        sections[target][name]+=n
        if is_commander: tagged.append(name)
    cmd=list(commanders) or list(sections["commander"])
    if not cmd: raise ValueError("Explicit commander(s), Commander section or *CMDR* tag required")
    if len(cmd)>2 or len(set(cmd))!=len(cmd): raise ValueError("Expected one or two distinct commanders")
    if set(sections["commander"])-set(cmd): raise ValueError("Commander metadata conflict")
    counts=sections["main"]+sections["commander"]
    if sum(counts.values())!=100: raise ValueError(f"Expected 100 cards including commander(s), got {sum(counts.values())}")
    for c in cmd:
        if counts[c]!=1: raise ValueError(f"Commander {c!r} must occur once, got {counts[c]}")
        del counts[c]
    return {"commanders":cmd,"mainboard":dict(sorted(counts.items(),key=lambda x:x[0].casefold()))}
def render(d,fmt,source=""):
    cmds=d["commanders"]; main=d["mainboard"]
    c="\n".join("1 "+x for x in cmds); m="\n".join(f"{n} {x}" for x,n in main.items())
    if fmt in ("headed","split"): return {"text":f"Commander\n{c}\n\nDeck\n{m}","commander_field":"; ".join(cmds),"mainboard":m}
    if fmt=="slash_headed": return {"text":f"// Commander\n{c}\n\n// Deck\n{m}"}
    if fmt=="commander_first": return {"text":c+"\n"+m}
    if fmt=="tagged": return {"text":"\n".join("1 "+x+" *CMDR*" for x in cmds)+"\n"+m}
    if fmt=="source_url": return {"url":source}
    if fmt=="url_encoded":
        expanded=["1 "+x for x in cmds]+["1 "+x for x,n in main.items() for _ in range(n)]
        return {"url":REG["edhpower"]["url"]+"?"+urlencode({"d":"~".join(expanded)+"~Z~"})}
    raise ValueError(fmt)
def prepare(manifest,out):
    manifest=Path(manifest); out=Path(out)
    if out.exists(): raise ValueError(f"Output directory already exists: {out}; use new run ID")
    with manifest.open() as f: rows=list(csv.DictReader(f))
    plans=[]; seen=set()
    # Validate all inputs before writing any files.
    for row in rows:
        deck_id=row.get("id") or slug(row["deck"])
        if not deck_id or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*",deck_id) or deck_id in seen: raise ValueError(f"Invalid/duplicate deck ID: {deck_id}")
        seen.add(deck_id); src=manifest.parent/row["list"]
        raw=src.read_text(); d=normalize(raw,[c.strip() for c in row["commander"].split(" | ") if c.strip()])
        d.update(id=deck_id,name=row["deck"],source=row.get("source",""),archived_bracket=row.get("archived_bracket",""),raw_sha256=sha(raw))
        d["deck_sha256"]=sha(json.dumps([d["commanders"],d["mainboard"]],sort_keys=True,ensure_ascii=False))
        plans.append((d,raw))
    for d,raw in plans:
        dest=out/d["id"]; dest.mkdir(parents=True)
        (dest/"original.txt").write_text(raw)
        write_json(dest/"deck.json",d)
        for key,r in REG.items():
            payload=render(d,r["format"],d["source"])
            write_json(dest/"payloads"/(key+".json"),dict(payload=payload,payload_sha256=sha(json.dumps(payload,sort_keys=True,ensure_ascii=False)),deck_sha256=d["deck_sha256"],tool=key,format=r["format"]))
    write_json(out/"manifest.json",{"decks":[d["id"] for d,_ in plans],"registry_sha256":sha((ROOT/"registry.csv").read_text()),"source_manifest":str(manifest),"source_manifest_sha256":sha(manifest.read_text())})
    return [d["id"] for d,_ in plans]
# Explicitly inspected field/button descriptions. Selectors may change; nothing inferred as a validated score.
FORMS={
"scrycheck": ("1 Sol Ring","Analyze deck","Paste list",None),
"salt": ("Decklist URL","Submit deck for analysis",None,None),
"arcmind": ("Paste your decklist","Analyze Deck",None,None),
"edhcheck": ("Deck input","Analyze Deck",None,None),
"ratemydecks": ("Your deck","Analyze",None,None),
"podbalance": ("^Decklist One card","Check bracket",None,"^Commander Optional"),
"powermeter": ("Paste your decklist here",("Analyze Deck","⚡ Analyze Deck"),None,None),
"brackcheck": ("^Decklist$","Check bracket","Paste list",None),
"mtginsider": ("Paste your decklist or deck link","Check my bracket",None,None),
"goodbuddies": ("Decklist","Check my deck",None,"Commander"),
"scrollvault": ("Decklist","Analyze deck",None,"Commander required for a pasted list"),
"playgroup": ("Paste your decklist or deck link","Estimate my bracket",None,None),
"draftsim": ("Paste a decklist, or load a precon","Analyze deck",None,None),
"arcane_tutor": ("Decklist, deck link or idea","Score deck",None,None),
"edhoptimizer": ("^Deck list$","Analyze my deck for free","List",None),
"iluro": ("^Decklist$","Calculate bracket",None,"^Commander Optional"),
}
def textbox(page,name):
    q=page.get_by_role("textbox",name=re.compile(name,re.I))
    if q.count()==1: return q
    if q.count()==0:
        try: q.wait_for(state="visible",timeout=4000); return q
        except Exception: pass
    q=page.get_by_placeholder(re.compile(name,re.I))
    if q.count()==1: return q
    raise ValueError(f"Textbox not uniquely identified: {name}")
def button(page,name):
    names=(name,) if isinstance(name,str) else name
    q=page.get_by_role("button",name=re.compile("^(?:"+"|".join(map(re.escape,names))+")$",re.I))
    if q.count()!=1: raise ValueError(f"Button not uniquely identified: {name}")
    return q
def capture(page,tool,d,payload,wait_seconds):
    r=REG[tool]
    if r["adapter"]=="encoded":
        page.goto(payload["url"],wait_until="domcontentloaded")
    else:
        page.goto(r["url"],wait_until="domcontentloaded")
        field,submit,tab,cmd=FORMS[tool]
        if tool=="arcmind":
            q=page.get_by_role("button",name="Decline optional uses")
            if q.count()==1: q.click()
        if tab:
            role="tab" if tool=="brackcheck" else "button"
            target=page.get_by_role(role,name=tab,exact=True)
            target.click()
            # Some reactive forms mount the textarea after the control is selected.
            page.get_by_role("textbox",name=re.compile(field,re.I)).wait_for(state="visible",timeout=15000)
        if tool=="scrycheck":
            # ScryCheck now has a dedicated commander autocomplete and a 99-card textarea.
            textbox(page,field).fill(payload["mainboard"])
            combo=page.get_by_role("combobox",name=re.compile("Commander",re.I))
            combo.fill(d["commanders"][0])
            page.get_by_role("option",name=d["commanders"][0],exact=True).click()
        else:
            textbox(page,field).fill(payload.get("text",payload.get("url","")))
        if cmd: textbox(page,cmd).fill(payload["commander_field"])
        if tool=="arcane_tutor":
            # The launcher changes from Build and score to Score deck after a list is recognized.
            page.get_by_role("button",name="Score deck",exact=True).wait_for(state="visible",timeout=15000)
        button(page,submit).click()
    # Capture not automatically score: the result may be an error or the input form.
    page.wait_for_timeout(wait_seconds*1000)
    return page.locator("body").inner_text(),page.url
def run(prepared,out,tools,decks,submit=False,allow_live=False,manual=False,wait_seconds=20):
    prepared=Path(prepared); out=Path(out)
    if not submit: raise ValueError("run submits deck data to third parties; use --submit for public decks only")
    if out.exists(): raise ValueError("Use a new results directory")
    pm=read_json(prepared/"manifest.json")
    if pm["registry_sha256"]!=sha((ROOT/"registry.csv").read_text()): raise ValueError("Registry changed since prepare; make a new preparation")
    decks=decks or pm["decks"]; tools=tools or list(REG)
    if not set(decks)<=set(pm["decks"]) or not set(tools)<=set(REG): raise ValueError("Unknown deck/tool")
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True)
    write_json(out/"run.json",{"decks":decks,"tools":tools,"prepared":str(prepared),"started_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"wait_seconds":wait_seconds})
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=not manual)
        for deck in decks:
            d=read_json(prepared/deck/"deck.json")
            if d["deck_sha256"]!=sha(json.dumps([d["commanders"],d["mainboard"]],sort_keys=True,ensure_ascii=False)): raise ValueError("Deck integrity mismatch")
            for tool in tools:
                obj=read_json(prepared/deck/"payloads"/(tool+".json")); r=REG[tool]; payload=obj["payload"]
                if obj["deck_sha256"]!=d["deck_sha256"] or obj["payload_sha256"]!=sha(json.dumps(payload,sort_keys=True,ensure_ascii=False)): raise ValueError("Payload integrity mismatch")
                dest=out/deck/tool; dest.mkdir(parents=True)
                receipt={"deck":deck,"tool":tool,"expected_commanders":d["commanders"],"deck_sha256":d["deck_sha256"],"payload_sha256":obj["payload_sha256"],"started_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"status":"not_run"}
                if r["format"]=="source_url" and (not allow_live or not payload.get("url") or (tool=="salt" and not re.match(r"^https://(?:www\.)?moxfield\.com/decks/",payload.get("url","")))):
                    receipt["reason"]="Mutable live URL or missing URL; opt in separately"
                elif len(d["commanders"])!=1 and r["adapter"]!="manual":
                    receipt["reason"]="Partner commander parsing by this site not verified; manual review required"
                elif r["adapter"]=="manual" and not manual:
                    receipt["reason"]="Manual adapter; see registry"
                else:
                    page=browser.new_page()
                    try:
                        page.set_default_timeout(15000)
                        if r["adapter"]=="manual":
                            page.goto(r["url"],wait_until="domcontentloaded")
                            print(f"Manual {deck}/{tool}: payload {prepared/deck/'payloads'/(tool+'.json')}. Submit public data if appropriate; Enter captures output, s skips.")
                            if input().strip().lower()=="s": raise RuntimeError("Operator skipped")
                            raw,url=page.locator("body").inner_text(),page.url
                        else: raw,url=capture(page,tool,d,payload,wait_seconds)
                        (dest/"visible_text.txt").write_text(raw)
                        receipt.update(status="needs_review",result_url=url,raw_sha256=sha(raw))
                        if re.search(r"verify (?:you are|that you are) human|checking your browser|captcha",raw,re.I): receipt["status"]="blocked"
                    except Exception as e:
                        receipt.update(status="error",reason=str(e))
                    finally: page.close()
                write_json(dest/"receipt.json",receipt)
                print(deck,tool,receipt["status"],flush=True)
        browser.close()
def import_reference(src,out):
    """Import a downloaded ScrollVault reference JSON; reject malformed lists individually."""
    j=read_json(src); out=Path(out)
    if out.exists(): raise ValueError("Reference output already exists")
    out.mkdir(parents=True); (out/"decklists").mkdir()
    accepted=[]; rejected=[]
    for r in j["decks"]:
        try:
            cmd=r["commander"]; cmds=cmd if isinstance(cmd,list) else [cmd]
            d=normalize(r["decklist"],cmds)
            i=r["id"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+",i): raise ValueError("Unsafe deck ID")
            file="decklists/"+i+".txt"
            if (out/file).exists(): raise ValueError("Duplicate reference ID")
            (out/file).write_text(r["decklist"])
            accepted.append({"id":i,"deck":r["deck_name"],"commander":" | ".join(cmds),"archived_bracket":r.get("expected_bracket",""),"source":r.get("source",{}).get("url",""),"list":file})
        except (KeyError,ValueError,TypeError) as e: rejected.append({"id":r.get("id"),"error":str(e)})
    with (out/"decks.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["id","deck","commander","archived_bracket","source","list"]);w.writeheader();w.writerows(accepted)
    write_json(out/"import_receipt.json",{"source_sha256":sha(Path(src).read_text()),"source_version":j.get("version"),"accepted":len(accepted),"rejected":rejected})
    print(len(accepted),"accepted;", len(rejected),"rejected")
def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("prepare"); a.add_argument("--manifest",default=str(ROOT/"baseline/decks.csv"));a.add_argument("--out",required=True)
    a=sub.add_parser("run");a.add_argument("--prepared",required=True);a.add_argument("--out",required=True);a.add_argument("--tools",nargs="+");a.add_argument("--decks",nargs="+");a.add_argument("--submit",action="store_true");a.add_argument("--allow-live-url",action="store_true");a.add_argument("--manual",action="store_true");a.add_argument("--wait-seconds",type=int,default=20)
    a=sub.add_parser("import-reference");a.add_argument("--json",required=True);a.add_argument("--out",required=True)
    z=p.parse_args()
    if z.command=="prepare": print("Prepared",prepare(z.manifest,z.out))
    elif z.command=="run": run(z.prepared,z.out,z.tools,z.decks,z.submit,z.allow_live_url,z.manual,z.wait_seconds)
    else: import_reference(z.json,z.out)
if __name__=="__main__": main()
