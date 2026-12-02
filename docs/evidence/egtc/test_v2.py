import copy
import pathlib
import tempfile
import unittest
import xml.etree.ElementTree as ET
import render_v2 as r

HERE=pathlib.Path(__file__).resolve().parent

class Controls(unittest.TestCase):
    def setUp(self):
        self.m,self.c,self.s=[r.load(HERE/p) for p in ("manifest.json","corpus-comparison.json","claims-summary.json")]
    def test_valid_and_committed_outputs(self):
        files=r.render_all(self.m,self.c,self.s)
        for name,text in files.items():
            self.assertEqual(text.encode(),(HERE/name).read_bytes(),name)
            if name.endswith(".svg"): ET.fromstring(text)
    def test_compensating_discrepancies(self):
        _,_,d,absolute,signed,bad=r.validate(self.m,self.c,self.s)
        self.assertEqual((absolute,signed,bad),(sum(map(abs,d)),sum(d),sum(x!=0 for x in d)))
        self.c["groups"][0]["claimed_bytes"]+=1
        self.c["groups"][2]["claimed_bytes"]-=1
        with self.assertRaises(ValueError): r.validate(self.m,self.c,self.s)
    def test_wrong_identity(self):
        self.c["report_id"]="invalid"
        with self.assertRaises(ValueError): r.validate(self.m,self.c,self.s)
    def test_wrong_classification(self):
        self.s["contradiction_types"]["quotation"]+=1
        with self.assertRaises(ValueError): r.validate(self.m,self.c,self.s)
    def test_missing_group(self):
        self.c["groups"].pop()
        with self.assertRaises(ValueError): r.validate(self.m,self.c,self.s)
    def test_reordered_group(self):
        self.c["groups"].reverse()
        with self.assertRaises(ValueError): r.validate(self.m,self.c,self.s)
    def test_extra_private_field(self):
        self.c["private_url"]="example"
        with self.assertRaises(ValueError): r.validate(self.m,self.c,self.s)
    def test_bool_rejected(self):
        self.c["groups"][0]["claimed_bytes"]=True
        with self.assertRaises(ValueError): r.validate(self.m,self.c,self.s)
    def test_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/"bad.json";p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError): r.load(p)
    def test_false_gate(self):
        self.m["acceptance_gate"]="PASS_LIMITED_CHECKS"
        with self.assertRaises(ValueError): r.validate(self.m,self.c,self.s)

if __name__=="__main__": unittest.main()
