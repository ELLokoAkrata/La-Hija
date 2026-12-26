import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):os.environ[k]="1"
import argparse,hashlib,json,platform,re,sys,time,unicodedata
from pathlib import Path
import psutil
if psutil.virtual_memory().available/2**30<.75:raise SystemExit("Guardia RAM .75 GiB")
import numpy as np
P=Path(__file__).resolve().parent
# Exact copy of E06-III vocabulary and feature code is packaged with the run.
from etapa6iii import CL, UNK, TRAIN, normal, match, xtext, soft
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(path,x):path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def guesses(q,lex):return sorted(k for k,v in lex.items() if k!="desconocido" and any(match(q,a) for a in v))
def excluded(q):
 n=normal(q)
 # Conservative domain/intent gate, not learned. Does not pretend to solve negation.
 return bool(re.search(r"\b(no|evita|precio|peso|fecha)\b",n)) or n.startswith(("que significa","como se relaciona","que relacion"))
def route(q,lex,guard=True):
 g=guesses(q,lex)
 return g[0] if len(g)==1 and (not guard or not excluded(q)) else "desconocido"
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--teacher",type=Path,default=P/"VISITA-SALIDA.json");ap.add_argument("--checkpoint",type=Path,default=P/"mlp-s21.npz");ap.add_argument("--out",type=Path,default=P/"runs");ap.add_argument("--selftest",action="store_true");a=ap.parse_args()
 if a.selftest:
  assert route("Dime color y version",TRAIN)=="desconocido"
  assert route("No me digas el color",TRAIN)=="desconocido"
  assert route("Dime el color",TRAIN)=="color"
  print("SELFTEST OK: single field, conflict, negation");return
 d=json.loads((P/"descubrimiento.json").read_text());test=json.loads((P/"test_reservado.json").read_text());teacher=json.loads(a.teacher.read_text())
 assert len(teacher)==len(d) and {r["id"] for r in teacher}=={r["id"] for r in d}
 byid={r["id"]:r for r in teacher};lex={k:list(v) for k,v in TRAIN.items()};pre={k:list(v) for k,v in TRAIN.items()};ledger=[]
 out=a.out/("etapa7-"+time.strftime("%Y%m%d-%H%M%S"));out.mkdir(parents=True,exist_ok=False)
 t=time.perf_counter();low=99;peak=0
 def guard():
  nonlocal low,peak
  low=min(low,psutil.virtual_memory().available/2**30);peak=max(peak,psutil.Process().memory_info().rss)
  if low<.75 or time.perf_counter()-t>120:raise RuntimeError("resource guard")
 for r in d:
  guard();p=byid[r["id"]];f=p["campo"];anchor=p["ancla"];status="reject";reason="reference does not validate proposal"
  assert f in CL and isinstance(p["confianza"],(float,int)) and 0<=p["confianza"]<=1
  if r["expected"]=="desconocido":
   if f=="desconocido" and anchor is None:status="abstained";reason="non single-field control"
  elif f==r["expected"] and anchor and match(r["query"],anchor) and normal(anchor)==normal(r["anchor"]):
   if route(r["query"],pre)==f:status="already_known";reason="base rule already resolves it"
   elif normal(anchor) in {normal(a) for k,v in lex.items() if k!=f for a in v}:reason="collision"
   else:lex[f].append(normal(anchor));status="accepted";reason="exact independent synthetic annotation matches"
  ledger.append(dict(id=r["id"],query=r["query"],expected=r["expected"],reference_anchor=r["anchor"],proposal=p,status=status,reason=reason))
 dump(out/"memoria_incremental.json",lex);dump(out/"validacion_propuestas.json",ledger)
 before=digest(a.checkpoint);w=np.load(a.checkpoint,allow_pickle=False);assert tuple(w["classes"])==CL and w["W"].shape==(768,16) and w["W2"].shape==(16,7)
 def ml(q):
  x=xtext(q)*w["idf"];x=x/max(np.linalg.norm(x),1e-9);z=np.tanh(x@w["W"]+w["b"])@w["W2"]+w["b2"];p=soft(z.reshape(1,-1)/float(w["temperature"]))[0];return CL[int(p.argmax())] if p.max()>=float(w["threshold"]) else "desconocido"
 decisions=[];stats={}
 for name,fun in [("base",lambda q:route(q,pre)),("memoria-sin-guardia",lambda q:route(q,lex,False)),("memoria-guardada",lambda q:route(q,lex)),("MLP-congelada-sombra",ml)]:
  rr=[];lat=[]
  for r in test:
   guard();now=time.perf_counter();f=fun(r["query"]);lat.append((time.perf_counter()-now)*1000);rr.append(dict(model=name,**r,proposal=f,correct=f==r["expected"],wrong_accepted=f!="desconocido" and f!=r["expected"],would_ask_unknown=f=="desconocido"))
  decisions.extend(rr);strata={}
  def summar(rows):return dict(n=len(rows),correct=sum(x["correct"] for x in rows),wrong_accepted=sum(x["wrong_accepted"] for x in rows),known_abstained=sum(x["would_ask_unknown"] and x["expected"]!="desconocido" for x in rows),unknown_total=sum(x["would_ask_unknown"] for x in rows))
  for st in sorted({r["stratum"] for r in rr}):strata[st]=summar([x for x in rr if x["stratum"]==st])
  stats[name]=dict(**summar(rr),strata=strata,median_ms=float(np.median(lat)),p95_ms=float(np.percentile(lat,95)))
 assert before==digest(a.checkpoint)
 summary=dict(status="complete",platform=platform.platform(),python=platform.python_version(),numpy=np.__version__,teacher_response_sha256=digest(a.teacher),checkpoint_sha256_unchanged=before,test_sha256=digest(P/"test_reservado.json"),discovery_sha256=digest(P/"descubrimiento.json"),discovery_rows=len(d),historical_teacher_batch_calls=1,recorded_teacher_queries=len(teacher),live_teacher_calls=0,test_teacher_calls=0,weights_trained=False,accepted=sum(r["status"]=="accepted" for r in ledger),already_known=sum(r["status"]=="already_known" for r in ledger),rejected=sum(r["status"]=="reject" for r in ledger),abstained=sum(r["status"]=="abstained" for r in ledger),memory_bytes=(out/"memoria_incremental.json").stat().st_size,wall_s=time.perf_counter()-t,ram_available_min_gib=low,python_rss_max_mib=peak/2**20,results=stats)
 dump(out/"resumen.json",summary)
 (out/"decisiones.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in decisions))
 lines=["# E07 · Aprender de la visita","Reproducción de una consulta histórica al visitante en un lote; ninguna llamada externa nueva; etiquetas sintéticas. No reentrenamiento ni modelo externo en test.","","## Propuestas"]
 for r in ledger:lines.append(f"- {r['id']}: {r['query']} / {r['proposal']['campo']} ({r['proposal']['ancla']}) => {r['status']} ({r['reason']})")
 lines+=["","| Método | Aciertos | Propuestas erróneas | Abstenciones conocidas |","|---|---:|---:|---:|"]
 for k,s in stats.items():lines.append(f"| {k} | {s['correct']}/{s['n']} | {s['wrong_accepted']} | {s['known_abstained']} |")
 for r in decisions:lines.append(f"- {r['model']} {r['id']}: {r['query']} => {r['proposal']} (esperado {r['expected']})")
 (out/"LECTURA.md").write_text("\n".join(lines),encoding="utf-8")
 print(json.dumps(summary,ensure_ascii=False));print("REGISTRO",out)
if __name__=="__main__":main()
