"""La Hija E13: prueba NLI local, no un verificador de hechos."""
import argparse, hashlib, json, os, platform, sys, tempfile, time
from pathlib import Path
from urllib.request import urlopen

BASE = "https://huggingface.co/onnx-community/multilingual-MiniLMv2-L6-mnli-xnli-ONNX/resolve/main/"
FILES = {
 "model.onnx": ("onnx/model.onnx","95743cad9148e16eac551a13ddccd5cef2bd1e3a56e325451a5e9212fea30cc9"),
 "model_int8.onnx": ("onnx/model_int8.onnx","55614f3c7da74184742eaa0006b978744437aa91de9ba4913db42f94d7844a8f"),
 "tokenizer.json": ("tokenizer.json","d0091a328b3441d754e481db5a390d7f3b8dabc6016869fd13ba350d23ddc4cd"),
 "config.json": ("config.json","3ebbbdf3c3803649b49715fd169207c0f42c4250dfea5dd304b1d8b8f745852a"),
}
LABELS = ["RESPALDA","NO_BASTA","CONTRADICE"]
GIB = 2**30
def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def ensure_files(root, model, download):
    root.mkdir(parents=True,exist_ok=True)
    for name in (model,"tokenizer.json","config.json"):
        dest=root/name; rel,expected=FILES[name]
        if dest.is_file():
            if sha(dest)!=expected: raise ValueError(f"SHA256 incorrecto: {dest}")
            continue
        if not download: raise FileNotFoundError(f"Falta {dest}; usa --download explícitamente.")
        fd,tmp=tempfile.mkstemp(dir=root,prefix=".download-")
        try:
            with os.fdopen(fd,"wb") as out,urlopen(BASE+rel,timeout=60) as response:
                while block:=response.read(1024*1024):out.write(block)
            if sha(Path(tmp))!=expected: raise ValueError("El hash descargado no coincide.")
            os.replace(tmp,dest)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
def aggregate(labels):
    if "RESPALDA" in labels and "CONTRADICE" in labels:return "CONFLICTO"
    if "RESPALDA" in labels:return "RESPALDA"
    if "CONTRADICE" in labels:return "CONTRADICE"
    return "NO_BASTA"
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model-dir",type=Path,default=Path("models/e13-minilm"))
    p.add_argument("--precision",choices=("fp32","int8"),default="fp32")
    p.add_argument("--download",action="store_true",help="Descarga explícita de pesos; no ejecuta inferencias.")
    p.add_argument("--premise",action="append",help="Texto fuente; repetir para comparar varias fuentes.")
    p.add_argument("--hypothesis",help="Afirmación que se evalúa.")
    p.add_argument("--input",type=Path,help="Lista JSON de {id,premises:[texto],hypothesis:texto}.")
    p.add_argument("--threshold",type=float,default=.8)
    p.add_argument("--threads",type=int,default=2)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if not (0<=a.threshold<=1) or a.threads<1:p.error("Umbral 0..1; threads >=1.")
    model="model.onnx" if a.precision=="fp32" else "model_int8.onnx"
    if a.download:
        if a.input or a.premise or a.hypothesis:p.error("Descarga y evaluación son pasos separados.")
        ensure_files(a.model_dir,model,True);print("Archivos verificados. Puedes desconectar Internet.");return
    if a.input and (a.premise or a.hypothesis):p.error("Elige --input o --premise/--hypothesis.")
    if a.input:cases=json.loads(a.input.read_text(encoding="utf-8"))
    elif a.premise and a.hypothesis:cases=[{"id":"manual","premises":a.premise,"hypothesis":a.hypothesis}]
    else:p.error("Indica los textos o un fichero JSON.")
    if not isinstance(cases,list) or not cases or len(cases)>10000:p.error("Entrada: entre 1 y 10000 casos.")
    ids=set()
    for c in cases:
        if not isinstance(c,dict) or not isinstance(c.get("id"),str) or not c["id"] or c["id"] in ids or not isinstance(c.get("hypothesis"),str) or not c["hypothesis"].strip() or not isinstance(c.get("premises"),list) or not (1<=len(c["premises"])<=8) or any(not isinstance(x,str) or not x.strip() for x in c["premises"]):
            p.error("Caso inválido o ID duplicado.")
        ids.add(c["id"])
    if a.output and a.output.exists():p.error("La salida ya existe; usa un nombre nuevo.")
    import psutil
    if psutil.virtual_memory().available<2*GIB:raise RuntimeError("Guardia: se requieren 2 GiB libres antes de iniciar esta prueba.")
    ensure_files(a.model_dir,model,False)
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    ort.disable_telemetry_events()
    t=time.perf_counter()
    cfg=json.loads((a.model_dir/"config.json").read_text())
    if cfg["id2label"]!={"0":"entailment","1":"neutral","2":"contradiction"}:raise RuntimeError("Mapa de clases inesperado.")
    tok=Tokenizer.from_file(str(a.model_dir/"tokenizer.json"))
    # Abstenerse si el par rebasa el contexto; no certificar a partir de evidencia truncada.
    opt=ort.SessionOptions();opt.intra_op_num_threads=a.threads;opt.inter_op_num_threads=1
    sess=ort.InferenceSession(str(a.model_dir/model),opt,providers=["CPUExecutionProvider"])
    load_ms=(time.perf_counter()-t)*1000
    proc=psutil.Process();peak=proc.memory_info().rss;minfree=psutil.virtual_memory().available
    rows=[]
    for c in cases:
        t=time.perf_counter();pairs=[];raw=[];gated=[]
        for premise in c["premises"]:
            if psutil.virtual_memory().available<.75*GIB:raise RuntimeError("Guardia durante inferencia: RAM libre < 0,75 GiB.")
            enc=tok.encode(premise,c["hypothesis"])
            if len(enc.ids)>512:
                pairs.append({"status":"contexto_excedido","tokens":len(enc.ids),"probabilities":None});raw.append("NO_BASTA");gated.append("NO_BASTA");continue
            values=sess.run(["logits"],{"input_ids":np.array([enc.ids],dtype=np.int64),"attention_mask":np.array([enc.attention_mask],dtype=np.int64)})[0][0]
            v=np.exp(values-values.max());v=v/v.sum();i=int(np.argmax(v));label=LABELS[i]
            raw.append(label);gated.append(label if v[i]>=a.threshold else "NO_BASTA")
            pairs.append({"status":"ok","tokens":len(enc.ids),"probabilities":dict(zip(LABELS,map(float,v)))})
            peak=max(peak,proc.memory_info().rss);minfree=min(minfree,psutil.virtual_memory().available)
        # Una fuente incompleta impide certificar el conjunto.
        if any(x["status"]!="ok" for x in pairs):raw_result=gated_result="NO_BASTA"
        else:raw_result=aggregate(raw);gated_result=aggregate(gated)
        rows.append({"id":c["id"],"argmax":raw_result,"threshold_label":gated_result,"pairs":pairs,"ms":(time.perf_counter()-t)*1000})
    result={"schema":"hija-e13-nli-v1","precision":a.precision,"threshold":a.threshold,"provider":sess.get_providers(),"threads":a.threads,"onnxruntime":ort.__version__,"python":platform.python_version(),"load_ms":load_ms,"sampled_peak_rss_mib":peak/2**20,"sampled_min_free_gib":minfree/GIB,"rows":rows}
    payload=json.dumps(result,ensure_ascii=False,indent=2)
    if a.output:
        with a.output.open("x",encoding="utf-8") as f:f.write(payload+"\n")
    print(payload)
if __name__=="__main__":
    try:main()
    except (RuntimeError,ValueError,FileNotFoundError) as e:sys.exit(str(e))
