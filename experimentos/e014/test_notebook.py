"""Comprobaciones CPU sin descargar pesos ni usar Colab/GPU."""
import ast
import copy
import json
import os
import tempfile
import unittest
from pathlib import Path

NOTEBOOK = Path(__file__).with_name("La_Hija_E014_Colab.ipynb")

class PublicNotebook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        cls.ns = {}
        # Se prueban las mismas celdas que ejecuta el estudiante.
        original = os.getcwd()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                os.chdir(tmp)
                for c in cls.nb["cells"]:
                    if c["metadata"].get("tags") in [["config"], ["data"]]:
                        exec(compile("".join(c["source"]),str(NOTEBOOK),"exec"),cls.ns)
                assert Path("ejemplo-e014.jsonl").is_file()
                cls.raw=Path("ejemplo-e014.jsonl").read_bytes()
        finally:
            os.chdir(original)

    def test_codigo_y_cuaderno_limpio(self):
        self.assertEqual(self.nb["nbformat"],4)
        for c in self.nb["cells"]:
            if c["cell_type"]=="code":
                self.assertEqual(c["outputs"],[])
                self.assertIsNone(c["execution_count"])
                code="".join(c["source"])
                # Magia de IPython, solo la celda de instalación.
                code="\n".join(l for l in code.splitlines() if not l.startswith("%pip "))
                ast.parse(code)
        self.assertEqual(len({c["id"] for c in self.nb["cells"]}),len(self.nb["cells"]))

    def test_demo_tamano_y_grupos(self):
        rows=self.ns["rows"]
        self.assertEqual(len(rows),48)
        groups={}
        for r in rows:
            groups.setdefault(r["grupo"],set()).add(r["split"])
        self.assertEqual(len(groups),12)
        self.assertTrue(all(len(s)==1 for s in groups.values()))
        self.assertEqual({s:sum(r["split"]==s for r in rows) for s in ("train","val","test")},{"train":32,"val":8,"test":8})

    def test_reproducible_y_propio(self):
        r=self.ns["cargar_jsonl"](self.raw)
        self.assertEqual(self.ns["dividir"](r,42),self.ns["rows"])
        self.assertEqual(self.ns["dividir"](self.ns["demo"](),42),self.ns["rows"])

    def test_rechaza_grupo_cruzado(self):
        rows=copy.deepcopy(self.ns["rows"])
        rows[0]["split"]="test" if rows[1]["split"]!="test" else "train"
        with self.assertRaises(ValueError): self.ns["dividir"](rows,42)

    def test_rechaza_pares_e_ids_duplicados_y_datos_incompletos(self):
        rows=self.ns["demo"]()
        for bad in (dict(rows[0]),dict(rows[0],id="otro"),dict(rows[0],id="irrepetible",answer="")):
            with self.assertRaises(ValueError): self.ns["dividir"](rows+[bad],42)

    def test_rechaza_ausencia_de_tipo_en_particion(self):
        rows=[r for r in self.ns["rows"] if not (r["split"]=="test" and r["tipo"]=="dialogo")]
        with self.assertRaises(ValueError): self.ns["dividir"](rows,42)

if __name__=="__main__":
    unittest.main()
