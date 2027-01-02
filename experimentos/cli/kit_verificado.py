"""Kit de voz E014 para Windows x64; Python estándar, sin servicios ni pip."""
from __future__ import annotations
import argparse
import ctypes
from ctypes import wintypes
import hashlib
import json
from pathlib import Path, PurePosixPath
import platform
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

TAG = "b13735"
ARCHIVO = f"llama-{TAG}-bin-win-cpu-x64.zip"
URL = f"https://github.com/ggml-org/llama.cpp/releases/download/{TAG}/{ARCHIVO}"
ARCHIVO_SHA256 = "00c6c040dd4937e81dd1a0c9960a2e7c26d6b72eb80c0c69d4c42e1f679c21fc"
ARCHIVO_BYTES = 27794999
MIN_INICIO = 1.85
MIN_DURANTE = 0.60
RAIZ = Path(__file__).resolve().parent

class ErrorKit(Exception):
    pass

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for bloque in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloque)
    return h.hexdigest()

def verificar_archivo(path):
    if not path.is_file() or path.stat().st_size != ARCHIVO_BYTES or sha256(path) != ARCHIVO_SHA256:
        raise ErrorKit(f"ZIP {ARCHIVO} no coincide con la descarga oficial. No se ejecuta.")

def miembro_seguro(info):
    nombre = info.filename
    p = PurePosixPath(nombre)
    if (p.is_absolute() or not p.parts or ".." in p.parts or
        "\\" in nombre or ":" in nombre or stat.S_ISLNK(info.external_attr >> 16)):
        raise ErrorKit("Entrada ZIP insegura: " + nombre)
    # Windows normaliza puntos/espacios finales y distingue mal mayúsculas.
    if any(x.endswith((".", " ")) or x in ("", ".") for x in p.parts):
        raise ErrorKit("Entrada ZIP ambigua: " + nombre)
    return p

def inventario(z):
    resultado = {}
    for info in z.infolist():
        p = miembro_seguro(info)
        if info.is_dir():
            continue
        key = p.as_posix().casefold()
        if key in resultado:
            raise ErrorKit("Entrada ZIP duplicada: " + info.filename)
        resultado[key] = (p, info)
    return resultado

def verificar_runtime(root):
    zip_path = root / ARCHIVO
    verificar_archivo(zip_path)
    runtime = root / "runtime"
    if not runtime.is_dir() or runtime.is_symlink():
        raise ErrorKit("No hay runtime preparado.")
    with zipfile.ZipFile(zip_path) as z:
        invent = inventario(z)
        existentes = {}
        for p in runtime.rglob("*"):
            if p.is_symlink():
                raise ErrorKit("Enlace inesperado en runtime.")
            if p.is_file():
                key = p.relative_to(runtime).as_posix().casefold()
                if key in existentes:
                    raise ErrorKit("Nombre duplicado en runtime.")
                existentes[key] = p
        if set(existentes) != set(invent):
            raise ErrorKit("El contenido de runtime difiere del ZIP oficial. No se sobrescribe.")
        for key, (_, info) in invent.items():
            fp = existentes[key]
            h = hashlib.sha256()
            with z.open(info) as f:
                for bloque in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(bloque)
            if fp.stat().st_size != info.file_size or sha256(fp) != h.hexdigest():
                raise ErrorKit("Binario modificado: " + info.filename)
    encontrados = [p for p in existentes.values() if p.name.casefold() == "llama-cli.exe"]
    if len(encontrados) != 1:
        raise ErrorKit("No hay un llama-cli.exe inequívoco.")
    return encontrados[0]

def preparar(root, permitir_red=False):
    archive = root / ARCHIVO
    runtime = root / "runtime"
    if not archive.exists():
        if not permitir_red:
            raise ErrorKit("Falta el ZIP oficial. Ejecuta PREPARAR-RUNTIME.bat una vez.")
        print("Descargando runtime CPU oficial de llama.cpp...", flush=True)
        # Temporal único; el archivo final solo aparece después de verificar.
        with tempfile.TemporaryDirectory(prefix="descarga-", dir=root) as tmp:
            dest = Path(tmp) / ARCHIVO
            with urllib.request.urlopen(URL, timeout=60) as r, dest.open("wb") as f:
                shutil.copyfileobj(r, f, 1024 * 1024)
            verificar_archivo(dest)
            # Sin sustituir una descarga que haya aparecido durante este proceso.
            if archive.exists():
                verificar_archivo(archive)
            else:
                dest.rename(archive)
    verificar_archivo(archive)
    if not runtime.exists():
        with tempfile.TemporaryDirectory(prefix="runtime-", dir=root) as tmp:
            stage = Path(tmp) / "runtime"
            stage.mkdir()
            with zipfile.ZipFile(archive) as z:
                for _, (rel, info) in inventario(z).items():
                    path = stage.joinpath(*rel.parts)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(info) as src, path.open("xb") as dst:
                        shutil.copyfileobj(src, dst, 1024 * 1024)
            if runtime.exists():
                raise ErrorKit("Otra preparación creó runtime. No se sobrescribe.")
            stage.rename(runtime)
    exe = verificar_runtime(root)
    print(f"Runtime {TAG} verificado.", flush=True)
    return exe

def seleccionar_modelo(root, sin_system=False):
    candidatos = sorted(p for p in root.glob("*.gguf") if p.is_file() and not p.is_symlink())
    if len(candidatos) != 1:
        raise ErrorKit("Deja exactamente un GGUF en la carpeta, junto a los .bat.")
    modelo = candidatos[0]
    identidad = root / "HIJA-SYSTEM.txt"
    if not sin_system and (not identidad.is_file() or identidad.is_symlink() or not identidad.stat().st_size):
        raise ErrorKit("Falta HIJA-SYSTEM.txt. Usa el control SIN-IDENTIDAD solo si lo deseas.")
    manifest = root / "SHA256-modelo.json"
    if manifest.is_file():
        m = json.loads(manifest.read_text(encoding="utf-8"))
        if m.get("model") != modelo.name or m.get("model_sha256") != sha256(modelo):
            raise ErrorKit("El nombre o SHA-256 del GGUF no coincide con el exportado.")
        if not sin_system and (m.get("system") != identidad.name or m.get("system_sha256") != sha256(identidad)):
            raise ErrorKit("El SHA-256 del system no coincide. Restaura el original o usa una copia manual sin manifiesto.")
        print("Modelo verificado con manifiesto del Colab.")
    else:
        print("Modelo manual sin manifiesto: verifica que provenga de tus propios datos o de una fuente confiable.")
    return modelo, None if sin_system else identidad

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
        *[(name, ctypes.c_ulonglong) for name in (
            "ullTotalPhys", "ullAvailPhys", "ullTotalPageFile", "ullAvailPageFile",
            "ullTotalVirtual", "ullAvailVirtual", "ullAvailExtendedVirtual")],
    ]

def ram_disponible():
    if sys.platform != "win32":
        raise ErrorKit("El lanzador gráfico .bat es para Windows x64.")
    m = MEMORYSTATUSEX()
    m.dwLength = ctypes.sizeof(m)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        raise ErrorKit("No se pudo medir RAM física disponible; se cancela por precaución.")
    return m.ullAvailPhys / 2**30

def guardia_inicio(medir=ram_disponible):
    libre = medir()
    print(f"RAM disponible: {libre:.2f} GiB (mínimo de inicio {MIN_INICIO:.2f}).", flush=True)
    if libre < MIN_INICIO:
        raise ErrorKit("RAM insuficiente. Cierra aplicaciones no necesarias, no procesos de seguridad.")
    return libre

def comando(exe, modelo, identidad, pregunta=None):
    args = [str(exe), "-m", str(modelo), "-c", "1024", "-t", "2",
            "-n", "160", "--temp", "0.3", "--repeat-penalty", "1.0"]
    if identidad:
        args += ["--system-prompt-file", str(identidad)]
    if pregunta is not None:
        args += ["-p", pregunta, "--single-turn", "--no-display-prompt", "--seed", "42"]
    return args

def vigilar(p, medir=ram_disponible, esperar=time.sleep):
    try:
        while p.poll() is None:
            if medir() < MIN_DURANTE:
                print("\nGuardia: RAM por debajo de 0.60 GiB. Se detiene solo esta instancia de llama.cpp.", flush=True)
                p.terminate()
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
                return 3
            esperar(.25)
        return p.returncode
    except KeyboardInterrupt:
        # Ctrl+C se propaga también al hijo; no tocar otros procesos.
        try:
            return p.wait(timeout=3)
        except subprocess.TimeoutExpired:
            p.terminate()
            return p.wait()
    except Exception:
        if p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill(); p.wait()
        raise

def windows_x64():
    if sys.platform != "win32" or platform.machine().lower() not in {"amd64", "x86_64"}:
        raise ErrorKit("Este kit utiliza llama.cpp oficial para Windows x64. En Linux/ARM usa la guía manual.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=["preparar", "iniciar", "verificar"])
    parser.add_argument("--sin-system", action="store_true")
    parser.add_argument("--pregunta", help="Prueba de un solo turno en vez del chat")
    ns = parser.parse_args()
    try:
        windows_x64()
        if ns.accion == "preparar":
            preparar(RAIZ, permitir_red=True)
            return 0
        modelo, identidad = seleccionar_modelo(RAIZ, ns.sin_system)
        exe = preparar(RAIZ, permitir_red=False)
        guardia_inicio()
        print("Modelo:", modelo.name, "| System:", identidad.name if identidad else "NO", flush=True)
        if ns.accion == "verificar":
            return 0
        print("Chat local sin API. /clear reinicia historial; /exit termina.", flush=True)
        p = subprocess.Popen(comando(exe, modelo, identidad, ns.pregunta), cwd=exe.parent)
        return vigilar(p)
    except (ErrorKit, OSError, ValueError, zipfile.BadZipFile) as e:
        print("NO INICIADO:", e, file=sys.stderr, flush=True)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
