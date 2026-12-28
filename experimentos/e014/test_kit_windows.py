"""Pruebas públicas CPU: fixtures propios, sin descarga ni ejecución de Windows."""
import ast
import base64
import hashlib
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/"kit_windows"))
import hija_local as kit

class KitTests(unittest.TestCase):
    def test_model_and_system(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); model=p/"test.gguf"; identity=p/"HIJA-SYSTEM.txt"
            with self.assertRaises(kit.ErrorKit): kit.seleccionar_modelo(p)
            model.write_bytes(b"fixture")
            with self.assertRaises(kit.ErrorKit): kit.seleccionar_modelo(p)
            identity.write_text("Eres una voz de prueba",encoding="utf-8")
            (p/"SHA256-modelo.json").write_text(json.dumps(dict(model=model.name,model_sha256=kit.sha256(model),system=identity.name,system_sha256=kit.sha256(identity))))
            self.assertEqual(kit.seleccionar_modelo(p),(model,identity))
            self.assertEqual(kit.seleccionar_modelo(p,True),(model,None))
            identity.write_text("alterada")
            with self.assertRaises(kit.ErrorKit): kit.seleccionar_modelo(p)
            self.assertEqual(kit.seleccionar_modelo(p,True),(model,None))
            model.write_bytes(b"alterado")
            with self.assertRaises(kit.ErrorKit): kit.seleccionar_modelo(p,True)
            (p/"otro.gguf").write_bytes(b"otro")
            with self.assertRaises(kit.ErrorKit): kit.seleccionar_modelo(p,True)

    def test_unsafe_zip(self):
        for name in ("../escape.dll","/absolute.dll","a\\b.exe","C:disco.dll","folder./file.exe"):
            with self.subTest(name=name), self.assertRaises(kit.ErrorKit):
                kit.miembro_seguro(zipfile.ZipInfo(name))
        with io.BytesIO() as b:
            with zipfile.ZipFile(b,"w") as z:
                z.writestr("FILE.exe",b"x");z.writestr("file.exe",b"y")
            with zipfile.ZipFile(b) as z,self.assertRaises(kit.ErrorKit):kit.inventario(z)

    def test_preparation_and_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); archive=p/kit.ARCHIVO
            with zipfile.ZipFile(archive,"w") as z:
                z.writestr("llama-cli.exe",b"falso binario, fixture")
                z.writestr("ggml.dll",b"fixture")
            # Sustituye constantes exclusivamente para probar el mecanismo con un ZIP ficticio.
            with patch.object(kit,"ARCHIVO_BYTES",archive.stat().st_size),patch.object(kit,"ARCHIVO_SHA256",kit.sha256(archive)):
                exe=kit.preparar(p)
                self.assertEqual(kit.preparar(p),exe)
                exe.write_bytes(b"alterado")
                with self.assertRaises(kit.ErrorKit):kit.preparar(p)
                self.assertEqual(exe.read_bytes(),b"alterado")
            with self.assertRaises(kit.ErrorKit):kit.verificar_archivo(archive)

    def test_no_network_default(self):
        with tempfile.TemporaryDirectory() as d,patch.object(kit.urllib.request,"urlopen") as request:
            with self.assertRaises(kit.ErrorKit):kit.preparar(Path(d))
            request.assert_not_called()

    def test_guard(self):
        self.assertEqual(kit.guardia_inicio(lambda:1.85),1.85)
        with self.assertRaises(kit.ErrorKit):kit.guardia_inicio(lambda:1.84)
        class Child:
            returncode=None
            def poll(self):return self.returncode
            def terminate(self):self.returncode=-15
            def wait(self,timeout=None):return self.returncode
        p=Child();self.assertEqual(kit.vigilar(p,lambda:.59,lambda _:None),3)
        self.assertEqual(p.returncode,-15)

    def test_command(self):
        exe,model,system=map(Path,("runtime/llama-cli.exe","prueba con espacio.gguf","HIJA-SYSTEM.txt"))
        a=kit.comando(exe,model,system)
        self.assertIn("--system-prompt-file",a)
        self.assertIn(str(model),a)
        b=kit.comando(exe,model,None,"¿Quién eres?")
        self.assertNotIn("--system-prompt-file",b)
        self.assertIn("--single-turn",b)
        self.assertIn("¿Quién eres?",b)

    def test_embedded_kit_matches_repo(self):
        nb=json.loads((HERE/"La_Hija_E014_Colab.ipynb").read_text())
        cells=[c for c in nb["cells"] if c["metadata"].get("tags")==["kit-windows"]]
        self.assertEqual(len(cells),1)
        tree=ast.parse("".join(cells[0]["source"]))
        assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="KIT_PAYLOAD" for t in n.targets))
        raw=base64.b64decode(ast.literal_eval(assignment.value),validate=True)
        expected={p.name:(p.read_text().replace("\n","\r\n").encode("ascii") if p.suffix==".bat" else p.read_bytes()) for p in (HERE/"kit_windows").iterdir() if p.is_file()}
        expected["LICENSE-GPL-3.0.txt"]=(HERE.parents[1]/"LICENSE").read_bytes()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            self.assertEqual(set(z.namelist()),set(expected))
            for name,data in expected.items():self.assertEqual(z.read(name),data,name)

if __name__=="__main__": unittest.main()
