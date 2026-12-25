from pathlib import Path
import subprocess, concurrent.futures
root=Path('ldraw')
base='https://library.ldraw.org/library/official/'
def get(name):
    name=name.replace('\\','/').lower()
    candidates= ['parts/'+name,'p/'+name] if '/' not in name else ['parts/'+name,'p/'+name]
    for candidate in candidates:
        f=root/candidate
        if f.exists(): return f
    # primitives far more common
    if not name.split('/')[0].isdigit() and not name.startswith('s/'): candidates.reverse()
    for candidate in candidates:
        try:
            r=subprocess.run(["curl","-fsSL","--max-time","12",base+candidate],capture_output=True)
            if r.returncode==0 and r.stdout.startswith(b'0 '):
                f=root/candidate; f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(r.stdout); return f
        except Exception as e: pass
    print('MISSING', name,flush=True)
    return None
def refs(p):
    return [l.split(maxsplit=14)[14].replace('\\','/').lower() for l in p.read_text(errors='replace').splitlines() if l.startswith('1 ') and len(l.split(maxsplit=14))==15]
seen=set(); todo={'48729b.dat','32607.dat','35480.dat','4697b.dat'}
with concurrent.futures.ThreadPoolExecutor(16) as ex:
    while todo:
        print('fetching',len(todo),sorted(todo),flush=True)
        seen |= todo
        files=list(ex.map(get,todo))
        if not all(files): raise RuntimeError('download failed')
        todo=set(x for f in files for x in refs(f))-seen
print('complete',len(seen),flush=True)
