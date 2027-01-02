"""Auditoría local del índice Git; lista positiva, no certificación de privacidad."""
from pathlib import Path
import hashlib
import re
import subprocess
import sys
ROOT = Path(__file__).resolve().parent
ALLOW = frozenset("""
.gitattributes
.gitignore
.github/workflows/check.yml
AGENTS.md
CONTRIBUTING.md
Cuaderno_Hija.md
Cuaderno_Hija.pdf
ESTADO.md
HANDOFF.md
LICENSE
README.md
assets/generar_banner.py
assets/hija.png
assets/hija.svg
auditar_publicacion.py
comprobar_documentacion.py
cuaderno_render.json
docs/EVOLUCION.md
docs/FRONTERA.md
docs/ROADMAP.md
docs/VALIDACION.md
docs/E05.md
examples/e05-fixture.json
etapa5.py
documentacion_manifest.json
entrenar.py
etapa2.py
etapa3.py
generar_cuaderno.py
generar_dataset_demo.py
hija_chat.py
inferir.py
probar_documentacion.py
requirements-docs.txt
requirements.txt
experimentos/e06-e07/etapa6.py
experimentos/e06-e07/etapa6ii.py
experimentos/e06-e07/etapa6iii.py
experimentos/e06-e07/etapa7.py
experimentos/e06-e07/etapa7ii.py
experimentos/e06-e07/preparar.py
experimentos/e06-e07/VISITA-ENTRADA.json
experimentos/e06-e07/VISITA-SALIDA.json
experimentos/e06-e07/VISITA-REGISTRO.md
experimentos/e06-e07/descubrimiento.json
experimentos/e06-e07/test_reservado.json
experimentos/e06-e07/mlp-s21.npz
experimentos/e06-e07/corpus_e06iii.jsonl
experimentos/e06-e07/memoria_incremental.json
experimentos/e06-e07/validacion_propuestas.json
experimentos/e06-e07/reproducir.py
experimentos/e06-e07/REPRODUCIR.bat
docs/E06-E07.md
docs/E11.md
experimentos/e11/demo.py
experimentos/e11/corpus.json
experimentos/e11/test_demo.py
examples/e11-demo.html
examples/e11-demo.json
docs/E12-E13.md
docs/E014.md
experimentos/e014/La_Hija_E014_Colab.ipynb
experimentos/e014/test_notebook.py
experimentos/e014/La_Hija_E014_C1_Inferencia.ipynb
experimentos/e014/test_c1_notebook.py
experimentos/e014/test_kit_windows.py
experimentos/e014/kit_windows/INICIAR-LA-HIJA.bat
experimentos/e014/kit_windows/LEEME.md
experimentos/e014/kit_windows/LICENSE-LLAMA-CPP.txt
experimentos/e014/kit_windows/PREPARAR-RUNTIME.bat
experimentos/e014/kit_windows/PROBAR-SIN-IDENTIDAD.bat
experimentos/e014/kit_windows/hija_local.py
experimentos/e13/minilm.py
experimentos/e13/requirements.txt
experimentos/e13/demo.json
experimentos/e13/test_minilm.py
experimentos/cli/DEMO-CORPUS.txt
experimentos/cli/test_catalog.py
experimentos/cli/test_slash.py
experimentos/cli/LICENSE
experimentos/cli/requirements.txt
experimentos/cli/kit_verificado.py
experimentos/cli/MANIFIESTO.sha256
experimentos/cli/runtime-lock-b13735-linux-x64.json
experimentos/cli/README.md
experimentos/cli/RESULTADOS.md
experimentos/cli/modelos.ejemplo.json
experimentos/cli/tests-publica.txt
experimentos/cli/INICIAR-LAB.bat
experimentos/cli/test_lab.py
experimentos/cli/laboratorio.py
experimentos/cli/slash_ui.py
docs/HISTORIA.md
experimentos/cli/La_Hija_Colab.ipynb
experimentos/cli/RESULTADOS-COLAB.md
experimentos/cli/test_colab.py
""".split())
BINARY = {"Cuaderno_Hija.pdf", "assets/hija.png"}
PATTERNS = {
    "ruta de usuario Windows": re.compile(r"[A-Za-z]:[/\\]+Users[/\\]+[^/\\\s]+", re.I),
    "ruta personal Unix": re.compile(r"/(?:home|Users)/[A-Za-z0-9_.-]+/", re.I),
    "clave privada": re.compile(r"-{5}BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-{5}"),
    "token de proveedor": re.compile(r"\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[A-Z0-9]{16})\b"),
    "credencial literal": re.compile(r"(?im)^\s*[a-z_]*(?:api_key|secret|password|access_token)\s*[:=]\s*[\x22\x27]?[A-Za-z0-9_/.+=-]{20,}[\x22\x27]?\s*$"),
}
def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])
def inspect(path, blob):
    if path == "experimentos/e06-e07/mlp-s21.npz":
        return [] if hashlib.sha256(blob).hexdigest() == "ade1adb12655ad8d756536911c7eff761b083193970618602e18bde22b556e37" else ["peso sintético no revisado"]
    if path in BINARY:
        sig = b"%PDF-" if path.endswith(".pdf") else b"\x89PNG\r\n\x1a\n"
        return [] if blob.startswith(sig) else ["firma binaria inesperada"]
    try:
        text = blob.decode("utf-8-sig")
    except UnicodeDecodeError:
        return ["archivo no textual"]
    return [name for name, pattern in PATTERNS.items() if pattern.search(text)]
def audit():
    entries = {}
    for line in git("ls-files", "--stage", "-z").split(b"\0"):
        if not line:
            continue
        info, path = line.split(b"\t", 1)
        mode, _, stage = info.decode("ascii").split()
        path = path.decode("utf-8")
        if stage != "0" or mode not in {"100644", "100755"}:
            print("RECHAZADO: nodo especial o conflicto", path)
            return 2
        entries[path] = mode
    problems = []
    for p in sorted(entries.keys() - ALLOW):
        problems.append((p, "fuera de la lista positiva"))
    for p in sorted(ALLOW - entries.keys()):
        problems.append((p, "archivo esperado ausente"))
    for p in sorted(entries.keys() & ALLOW):
        for issue in inspect(p, git("show", ":" + p)):
            problems.append((p, issue))
    for p, issue in problems:
        print("RECHAZADO:", p, "-", issue)
    if problems:
        return 2
    print(f"OK: {len(entries)} archivos del índice permitidos; patrones examinados.")
    print("PENDIENTE: revisión humana de contenido, binarios, metadatos e historial.")
    return 0
def selftest():
    assert not inspect("README.md", b"Documento de ejemplo sin secretos")
    assert inspect("README.md", ("C:/"+ "Users/ejemplo/dato.txt").encode())
    assert inspect("README.md", ("sk-"+"x"*25).encode())
    assert inspect("Cuaderno_Hija.pdf",b"no es PDF")
    assert "dataset.jsonl" not in ALLOW and "runs/log.txt" not in ALLOW
    print("AUTOPRUEBA: 5 controles OK (fixtures sintéticos).")
if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        raise SystemExit(audit())
