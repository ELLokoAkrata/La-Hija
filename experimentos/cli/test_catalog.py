import json,tempfile,pathlib,unittest
from unittest.mock import patch
import laboratorio as L
class CatalogTests(unittest.TestCase):
 def test_empty(self):
  self.assertEqual(L.load_catalog(None),{})
 def test_good(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'m.gguf';p.write_bytes(b'GGUF'+b'x'*1234)
   h=L.sha(p);c=pathlib.Path(d)/'cat.json';c.write_text(json.dumps({'version':1,'models':[{'name':'modelo propio','sha256':h,'roles':['poema']}]}))
   cat=L.load_catalog(c)
   self.assertEqual(L.validate_model(p,cat),(h,'modelo propio',True))
   self.assertEqual(L.validate_model(p)[2],False)
 def test_reject_url_and_invalid_role(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'cat.json'
   for row in [{'name':'x','sha256':'a'*64,'roles':['shell']},{'name':'x','sha256':'a'*64,'roles':['poema'],'url':'https://example.com'},{'name':'x','sha256':'abc','roles':['poema']}]:
    p.write_text(json.dumps({'version':1,'models':[row]}))
    with self.assertRaises(L.LabError):L.load_catalog(p)
 def test_no_weights_auto_without_catalog(self):
  obj=object.__new__(L.Lab);obj.catalog={};obj.models=[]
  with patch.object(L,'sha') as h:
   obj.choose_auto('poema');h.assert_not_called()
if __name__=='__main__':unittest.main()
