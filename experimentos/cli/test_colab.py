"""Control estructural de notebook de inferencia; no descarga ni ejecuta modelos en CI."""
from pathlib import Path
import json, unittest

class ColabNotebook(unittest.TestCase):
    def test_notebook(self):
        p=Path(__file__).with_name("La_Hija_Colab.ipynb")
        nb=json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(nb["nbformat"],4)
        self.assertEqual(len({c["id"] for c in nb["cells"]}),len(nb["cells"]))
        sources=[]
        for c in nb["cells"]:
            if c["cell_type"]=="code":
                self.assertEqual(c["outputs"],[])
                self.assertIsNone(c["execution_count"])
                code="".join(c["source"]); compile(code,c["id"],"exec")
                sources.append(code)
        text="\n".join(sources)
        for invariant in ("447dfb3b527243f50fcff259e05f7a5fe64b82ca49160a33c53719c170645fe7","225f8bc8050b5a897390e2d686dff5c61603c1f830351d2c2563855ad09f9dd5","verify_linux_runtime","sin_system","SHA256_PROPIO","lab.release()"):
            self.assertIn(invariant,text)
        self.assertNotIn("drive.mount",text)
if __name__=="__main__":unittest.main()
