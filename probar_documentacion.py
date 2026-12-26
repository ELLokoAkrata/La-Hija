import json,tempfile,unittest
from pathlib import Path
from comprobar_documentacion import check,register,stamp_pdf
class Tests(unittest.TestCase):
 def setUp(self):
    self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name)
    for name in ("AGENTS.md","ESTADO.md","README.md","HANDOFF.md","Cuaderno_Hija.md"):(self.p/name).write_text("base",encoding="utf-8")
    (self.p/"Cuaderno_Hija.pdf").write_bytes(b"%PDF-test")
    (self.p/"documentacion_manifest.json").write_text(json.dumps({"active_handoff":"HANDOFF.md","runs":{}}))
    (self.p/"runs"/"r1").mkdir(parents=True);(self.p/"runs"/"r1"/"resultado.json").write_text('{"status":"finished"}')
    stamp_pdf(self.p,"fixture")
 def tearDown(self):self.t.cleanup()
 def test_missing_handoff(self):self.assertEqual(check(self.p,lambda _:None),2)
 def test_registered(self):
    (self.p/"HANDOFF.md").write_text("r1")
    register(self.p,"r1","verificado");self.assertEqual(check(self.p,lambda _:None),0)
 def test_changed_result(self):
    (self.p/"HANDOFF.md").write_text("r1");register(self.p,"r1","verificado")
    (self.p/"runs"/"r1"/"resultado.json").write_text('{"status":"finished","x":1}')
    self.assertEqual(check(self.p,lambda _:None),2)
 def test_stale_pdf(self):
    (self.p/"HANDOFF.md").write_text("r1");register(self.p,"r1","verificado")
    (self.p/"Cuaderno_Hija.md").write_text("cambio");self.assertEqual(check(self.p,lambda _:None),2)
 def test_threshold(self):
    (self.p/"HANDOFF.md").write_text("r1");register(self.p,"r1","verificado")
    (self.p/"ESTADO.md").write_text("x"*2550);self.assertEqual(check(self.p,lambda _:None),1)
    (self.p/"ESTADO.md").write_text("x"*3000);self.assertEqual(check(self.p,lambda _:None),2)
 def test_running(self):
    (self.p/"runs"/"r1"/"resultado.json").write_text('{"status":"running"}')
    self.assertEqual(check(self.p,lambda _:None),1)
if __name__=="__main__":unittest.main(verbosity=2)
