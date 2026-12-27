"""Pruebas sin descarga, pesos ni red."""
import unittest, tempfile
from pathlib import Path
from minilm import aggregate, ensure_files, sha

class TestNLI(unittest.TestCase):
    def test_aggregate(self):
        self.assertEqual(aggregate(["RESPALDA", "CONTRADICE"]), "CONFLICTO")
        self.assertEqual(aggregate(["NO_BASTA"]), "NO_BASTA")
        self.assertEqual(aggregate(["RESPALDA","NO_BASTA"]), "RESPALDA")
        self.assertEqual(aggregate(["CONTRADICE","NO_BASTA"]), "CONTRADICE")
    def test_no_implicit_download(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                ensure_files(Path(d),"model.onnx",False)
    def test_bad_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"model.onnx"
            p.write_bytes(b"not a model")
            with self.assertRaises(ValueError):
                ensure_files(Path(d),"model.onnx",False)
if __name__=="__main__":unittest.main(verbosity=2)
