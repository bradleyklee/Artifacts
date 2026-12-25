"""Verify LDraw transitive dependencies, CAD records and enumeration; no Blender required."""
from pathlib import Path
from collections import Counter
import json
from enumerate import report
ROOT = Path(__file__).resolve().parent
def verify():
    library = ROOT / "ldraw"
    parts = list(library.rglob("*.dat"))
    assert len(parts) == 66
    for path in parts:
        for line in path.read_text(errors="strict").splitlines():
            s = line.split()
            if s and s[0] == "1":
                ref = " ".join(s[14:]).lower().replace("\\", "/")
                assert (library/"parts"/ref).exists() or (library/"p"/ref).exists(), (path, ref)
    models = json.loads((ROOT/"asym_results.json").read_text())
    assert len(models) == 4
    counts = {"32828.dat":5,"65578.dat":5,"85861.dat":5,"32607.dat":6,
              "98138.dat":6,"35480.dat":3,"48729b.dat":2,"4697b.dat":1}
    for model in models:
        assert len(model["parts"]) == 33
        assert Counter(line.split()[-1] for line in model["parts"]) == counts
    assert models[1]["tree"] == "(1,((1,1),((1,1),1)))"
    mpd_lines=(ROOT/"Typogeometries_Asymmetric_Bonsais.mpd").read_text().splitlines()
    for row in models:
        assert all(line.strip() in mpd_lines for line in row["parts"])
    result = report()
    assert result == json.loads((ROOT/"enumeration.json").read_text()) or json.loads(json.dumps(result)) == json.loads((ROOT/"enumeration.json").read_text())
    print("PASS: four 33-part models; 66 transitive LDraw definitions; 60 words, 20 valid, 28 labelled orders.")
if __name__ == "__main__":
    verify()
