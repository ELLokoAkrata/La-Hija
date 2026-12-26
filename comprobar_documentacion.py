"""Comprobador documental de La Hija (solo lectura por defecto).
No lee dataset, pesos ni conversaciones. Salida: 0 OK, 1 aviso, 2 pendiente/error.
"""
from pathlib import Path
import argparse, hashlib, json, datetime, re, sys, os, tempfile
ROOT=Path(__file__).resolve().parent
MANIFEST="documentacion_manifest.json"
STAMP="cuaderno_render.json"
LIMITS={"AGENTS.md":4500,"ESTADO.md":3000,"README.md":8000}
def read(path):return path.read_text(encoding="utf-8-sig")
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):return json.loads(read(path))
def atomic_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2);f.write("\n");name=f.name
    os.replace(name,path)
def now():return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
def stamp_pdf(root=ROOT,origin="generador; verificar visualmente antes de entregar"):
    source=root/"Cuaderno_Hija.md";pdf=root/"Cuaderno_Hija.pdf"
    if not pdf.read_bytes().startswith(b"%PDF-"):raise ValueError("PDF inválido")
    atomic_json(root/STAMP,{"source_sha256":digest(source),"pdf_sha256":digest(pdf),"fecha":now(),"origen":origin})
def context(root):
    m=load(root/MANIFEST)
    active=Path(m["active_handoff"])
    if active.is_absolute() or ".." in active.parts or not (active==Path("HANDOFF.md") or active.parts[:2]==("archivo","handoff")):
        raise ValueError("volumen activo inválido")
    hs=[root/"HANDOFF.md"]+list((root/"archivo"/"handoff").glob("*.md"))
    if root/active not in hs:hs.append(root/active)
    text="\n".join(read(p) for p in hs if p.is_file())
    return m,active,text
def result(p):
    for name in ("resumen.json","resultado.json"):
        f=p/name
        if f.is_file():
            try:
                d=load(f)
                return f,str(d.get("status","desconocido"))
            except (ValueError,OSError):return f,"ilegible"
    return None,"sin resultado"
def register(root,name,note):
    if not re.fullmatch(r"[A-Za-z0-9_-]+",name):raise ValueError("ID de run inválido")
    m,active,history=context(root);p=root/"runs"/name
    f,status=result(p)
    if not f or status not in ("complete","finished"):raise ValueError("run no concluido")
    if name not in history:raise ValueError("primero registrar ID del run en HANDOFF")
    if not note.strip():raise ValueError("motivo documental requerido")
    m.setdefault("runs",{})[name]={"result":f.name,"sha256":digest(f),"nota":note,"fecha":now()}
    atomic_json(root/MANIFEST,m)
def check(root=ROOT,emit=print):
    exitcode=0
    def show(level,msg):
        nonlocal exitcode
        exitcode=max(exitcode,{"OK":0,"AVISO":1,"PENDIENTE":2}[level]);emit(f"{level:9s} {msg}")
    try:m,active,history=context(root)
    except (OSError,ValueError,KeyError) as err:
        show("PENDIENTE",f"Manifiesto/volumen: {err}");return exitcode
    for rel,limit in {**LIMITS,str(active):16000}.items():
        p=root/rel
        if not p.is_file():show("PENDIENTE",f"Falta {rel}");continue
        n=len(read(p))
        level="PENDIENTE" if n>=limit else "AVISO" if n>=0.85*limit else "OK"
        show(level,f"{rel}: {n}/{limit} caracteres"+(" - preparar rotación" if rel==str(active) and level!="OK" else ""))
    if str(active)!="HANDOFF.md":
        state=read(root/"ESTADO.md")
        if active.as_posix() not in state.replace("\\","/"):show("PENDIENTE","ESTADO.md no enlaza el volumen activo")
    if not (root/"Cuaderno_Hija.md").is_file() or not (root/"Cuaderno_Hija.pdf").is_file():
        show("PENDIENTE","Falta fuente o PDF")
    else:
        try:
            a=load(root/STAMP)
            if a["source_sha256"]!=digest(root/"Cuaderno_Hija.md"):show("PENDIENTE","Cuaderno fuente cambió: regenerar y revisar PDF")
            elif a["pdf_sha256"]!=digest(root/"Cuaderno_Hija.pdf"):show("PENDIENTE","PDF no coincide con último render registrado")
            else:show("OK","Cuaderno fuente y PDF coinciden con sello de render")
        except (OSError,KeyError,ValueError):show("PENDIENTE","Falta sello válido del PDF")
    registered=m.get("runs",{})
    found=set()
    for p in sorted((root/"runs").iterdir()) if (root/"runs").is_dir() else []:
        if not p.is_dir():continue
        found.add(p.name);f,status=result(p)
        if status not in ("complete","finished"):
            show("AVISO",f"{p.name}: {status}; comprobar si está activo o interrumpido; no certificar cierre");continue
        q=registered.get(p.name)
        if p.name not in history:show("PENDIENTE",f"{p.name}: falta entrada en HANDOFF")
        elif not q:show("PENDIENTE",f"{p.name}: falta registrar revisión documental")
        elif q.get("result")!=f.name or q.get("sha256")!=digest(f):show("PENDIENTE",f"{p.name}: resultado cambió desde revisión")
        else:show("OK",f"{p.name}: cerrado y registrado")
    for name in sorted(set(registered)-found):show("PENDIENTE",f"{name}: run registrado ya no está disponible")
    if not found:show("OK" if m.get("starter") else "AVISO","Copia inicial pública sin runs" if m.get("starter") else "No se encontraron runs")
    show("OK","El chequeo no valida calidad científica ni contenido visual del PDF.")
    return exitcode
def main():
    p=argparse.ArgumentParser();p.add_argument("--registrar");p.add_argument("--nota",default="")
    a=p.parse_args()
    if a.registrar:register(ROOT,a.registrar,a.nota)
    sys.exit(check())
if __name__=="__main__":main()
