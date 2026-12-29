"""Pruebas locales rápidas: no descargan modelos ni ejecutan GPU."""
import ast, json, tempfile, unittest
from pathlib import Path
NOTEBOOK=Path(__file__).with_name("La_Hija_E014_C1_Inferencia.ipynb")
class TestC1(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.nb=json.loads(NOTEBOOK.read_text(encoding="utf-8")); cls.ns={}
  for c in cls.nb["cells"]:
   if c["id"] in ("config","data","funcs"):
    exec("".join(c["source"]),cls.ns)
 def test_clean_ast(self):
  self.assertEqual(self.nb["nbformat"],4)
  ids=[c["id"] for c in self.nb["cells"]]; self.assertEqual(len(ids),len(set(ids)))
  for c in self.nb["cells"]:
   if c["cell_type"]=="code":
    self.assertEqual(c["outputs"],[]);self.assertIsNone(c["execution_count"])
    ast.parse("".join(l for l in c["source"] if not l.startswith("%pip")))
 def test_plans(self):
  n=self.ns
  for smoke,size in ((True,3),(False,54)):
   a=n["cases_schedule"](n["CASES"],n["SEEDS"],n["PROFILES"],smoke)
   self.assertEqual(len(a),size);self.assertEqual(len({(x["id"],p,s) for x,p,s in a}),size)
   self.assertEqual(a,n["cases_schedule"](n["CASES"],n["SEEDS"],n["PROFILES"],smoke))
 def test_metrics(self):
  f=self.ns["repetition_metrics"]
  self.assertGreater(f("a b c a b c")["trigramas_repetidos"],0)
  self.assertTrue(f("peepppppp")["repeticion_caracter"])
  self.assertFalse(f("un texto normal")["repeticion_caracter"])
  self.assertEqual(f("")["trigramas_repetidos"],0)
 def test_data_validation(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"x.jsonl";r=self.ns["DEMO"][0];p.write_text(json.dumps(r)+"\n",encoding="utf-8")
   self.assertEqual(self.ns["load_cases"](p),[r])
   p.write_text((json.dumps(r)+"\n")*2,encoding="utf-8")
   with self.assertRaises(ValueError): self.ns["load_cases"](p)
   p.write_text(json.dumps({"id":"1"})+"\n",encoding="utf-8")
   with self.assertRaises(ValueError): self.ns["load_cases"](p)
if __name__=="__main__":unittest.main()
