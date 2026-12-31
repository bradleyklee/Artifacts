import unittest,tempfile,csv,json
from pathlib import Path
from collection import normalize,render,prepare,REG,read_json,import_reference,FORMS
from calibrate import zscore,bracket
from report import validate,matrix
from urllib.parse import urlparse,parse_qs
class Tests(unittest.TestCase):
    def test_export(self):
        d=normalize("Commander\n1 Arcum Dagsson (CSP) 27 *F* #General\nDeck\n97 Island (EOE) 270 #Ramp\n1 Fire // Ice\n1 Who (What)\nMaybeboard\n1 Sol Ring")
        self.assertEqual(d["commanders"],["Arcum Dagsson"])
        self.assertEqual(d["mainboard"],{"Island":97,"Fire // Ice":1,"Who (What)":1})
        for fmt in ("headed","slash_headed","tagged"):
            self.assertEqual(normalize(render(d,fmt)["text"]),d)
        self.assertEqual(normalize(render(d,"commander_first")["text"],d["commanders"]),d)
    def test_reject(self):
        for t,c in [("100 Island",[]),("99 Island",["Island"]),("1 Arcum Dagsson\n98 Island",["Arcum Dagsson"]),("2 Arcum Dagsson\n98 Island",["Arcum Dagsson"])]:
            with self.assertRaises(ValueError):normalize(t,c)
    def test_partners(self):
        d=normalize("1 A *CMDR*\n1 B *CMDR*\n98 Island")
        self.assertEqual(d["commanders"],["A","B"])
        self.assertEqual(normalize(render(d,"tagged")["text"]),d)
    def test_prepare(self):
        with tempfile.TemporaryDirectory() as td:
            o=Path(td)/"prepared";ids=prepare("baseline/decks.csv",o)
            self.assertEqual(len(ids),4)
            for d in ids:
                deck=read_json(o/d/"deck.json")
                self.assertEqual(sum(deck["mainboard"].values())+len(deck["commanders"]),100)
                self.assertEqual(len(list((o/d/"payloads").glob("*.json"))),len(REG))
            with self.assertRaises(ValueError):prepare("baseline/decks.csv",o)
    def test_encoded_quantities(self):
        d=normalize("1 Arcum Dagsson\n99 Island",["Arcum Dagsson"])
        raw=parse_qs(urlparse(render(d,"url_encoded")["url"]).query)["d"][0]
        self.assertEqual(raw.split("~")[:-2],["1 Arcum Dagsson"]+["1 Island"]*99)
    def test_matrix_gate(self):
        with tempfile.TemporaryDirectory() as td:
            prepared=Path(td)/"prepared"; prepare("baseline/decks.csv",prepared)
            d=read_json(prepared/"universal-computer/deck.json")
            base={"tool":"test","deck_sha256":d["deck_sha256"],"expected_commander":"Arcum Dagsson","observed_commander":"Arcum Dagsson","card_count":"100","status":"valid","bracket_min":"2","bracket_max":"3"}
            validate(base,d)
            with self.assertRaises(ValueError):validate(base|{"observed_commander":"Other"},d)
            with self.assertRaises(ValueError):validate(base|{"deck_sha256":"stale"},d)
            with self.assertRaises(ValueError):validate(base|{"card_count":"99"},d)
            counts,stats,complete=matrix(prepared,"regression/observations.csv",Path(td)/"matrix")
            self.assertEqual(stats["valid"],46)
            self.assertEqual(complete,10)
    def test_floor_gate(self):
        d={"id":"x","deck_sha256":"hash","commanders":["Arcum Dagsson"]}
        r={"tool":"manaforge","deck_sha256":"hash","expected_commander":"Arcum Dagsson","observed_commander":"Arcum Dagsson","card_count":"100","status":"floor_only","floor_reported":"3"}
        validate(r,d)
        for bad in ({"observed_commander":"Other"},{"card_count":"99"},{"floor_reported":"6"}):
            with self.assertRaises(ValueError):validate(r|bad,d)
    def test_adapter_coverage(self):
        self.assertEqual(set(FORMS),{k for k,v in REG.items() if v["adapter"] in ("paste","paste_tab","url")})
    def test_reference(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"reference.json"
            p.write_text(json.dumps({"version":"test","decks":[{"id":"test","deck_name":"Example","commander":"Arcum Dagsson","decklist":"1 Arcum Dagsson\n99 Island","expected_bracket":3,"source":{"url":"https://example.org"}}]}))
            import_reference(p,Path(td)/"ref")
            self.assertEqual(read_json(Path(td)/"ref/import_receipt.json")["accepted"],1)
    def test_gaussian(self):
        self.assertEqual(zscore(2,[1,2,3]),0)
        self.assertEqual(bracket(0),3)
        self.assertEqual(bracket(2.1),5)
        self.assertLess(zscore(0,[1,2,3]),zscore(4,[1,2,3]))
if __name__=="__main__":unittest.main()
