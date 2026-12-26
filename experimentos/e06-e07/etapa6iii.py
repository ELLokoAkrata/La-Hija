import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):os.environ[k]="1"
import argparse,collections,csv,datetime,hashlib,json,math,platform,re,statistics,time,unicodedata
from pathlib import Path
import psutil
if psutil.virtual_memory().available/2**30<.75:raise SystemExit("Guardia RAM .75 GiB")
import numpy as np
CL=("version","color","capacidad","material","estado","licencia","desconocido")
UNK=6
BASE={"version":["version","edicion","release","revision"],"color":["color","tono","pigmento"],"capacidad":["capacidad","volumen","litros"],"material":["material","fabricado","composicion"],"estado":["estado","funciona","situacion"],"licencia":["licencia","permiso","licenciamiento"]}
# Only training data build the extended lexicon. No test terms added afterward.
TRAIN={"version":["version","edicion","release","revision","actualizacion","numero de entrega","generacion"],
"color":["color","tono","pigmento","tonalidad","coloracion","matiz","apariencia cromatica"],
"capacidad":["capacidad","volumen","litros","cantidad que cabe","cabida","almacenamiento","cupo"],
"material":["material","fabricado","composicion","fabricacion","materia prima","aleacion","hecho"],
"estado":["estado","funciona","situacion","funcionamiento","operativo","condicion actual","averia"],
"licencia":["licencia","permiso","licenciamiento","derechos de uso","autorizacion","redistribucion","uso comercial"],
"desconocido":["precio","peso","fecha de compra","nombre del vendedor","direccion","horario","que sabes","descripcion completa","cuanto cuesta","quien lo hizo","no me interesa","version y color"]}
VAL={"version":["versiones","que edicion","ultima revision"],"color":["colores","de que tono","tonalidades"],"capacidad":["capacidades","cuantos litros","volumen total"],"material":["materiales","de que esta fabricado","composicion fisica"],"estado":["como funciona","en que estado","esta operativo"],"licencia":["licencias","permisos","licencia de uso"],"desconocido":["donde lo compraron","hora de llegada","color y material","que se sabe","presupuesto","no especificado"]}
# Fixed authored queries. No templates within test, independent wording.
TEST={
"version":[["¿Cuál es la revisión del equipo?","Me falta el número de entrega.","Dime la edición que corresponde."],["¿Qué versionado tiene el aparato?","¿Está actualizado a qué generación?","¿Qué revisiones registra?"],["¿De qué tirada se trata?","¿Qué iteración del producto es?","¿Cuál es el número que distingue esta compilación de la anterior?"]],
"color":[["¿De qué tono es la pieza?","Indica el pigmento de la cubierta.","Necesito saber el matiz."],["¿Qué tonalidades lleva el equipo?","¿Qué coloraciones aparecen?","¿Cómo está pigmentado?"],["¿Qué cromatismo tiene?","¿Qué pinta tiene la cubierta, azul o roja?","¿Con qué aspecto visual se pintó?"]],
"capacidad":[["¿Cuántos litros admite?","¿Qué cabida tiene el recipiente?","Indícame el volumen registrado."],["¿Cuánto almacenaría?","¿Cuáles son sus capacidades?","¿Qué cubicación consta?"],["¿Cuál es su cubicaje?","¿Se le pueden echar veinte unidades o solo diez?","¿Hasta dónde se puede llenar sin desbordar?"]],
"material":[["¿De qué está fabricado?","Dime cuál es la materia prima.","¿Qué aleación se utilizó?"],["¿Qué materiales usaron?","¿Cómo lo fabricaron y con qué?","¿Qué componentes componen la pieza?"],["¿Es de metal o de madera?","¿Qué sustancia constituye la carcasa?","¿Qué usaron para construirlo físicamente?"]],
"estado":[["¿Qué estado consta en la ficha?","Me gustaría saber si funciona.","¿Hay alguna avería?"],["¿Se encuentra funcionando?","¿Está operativa la máquina?","¿Cuáles son las condiciones actuales?"],["¿Sigue en marcha o se detuvo?","¿Está vivo ese dispositivo?","¿Se encuentra listo para trabajar o fuera de servicio?"]],
"licencia":[["¿Qué licencia tiene?","¿Hay permiso de redistribución?","¿Qué derechos de uso tiene el programa?"],["¿Está licenciado?","¿Qué autorizaciones existen?","¿Se permite redistribuirlo?"],["¿Qué régimen jurídico le corresponde?","¿Puedo copiar el programa y venderlo legalmente?","¿Estoy autorizado a compartir el software con terceros?"]],
"desconocido":[["¿Cuánto pesa la pieza?","¿Quién la vendió?","¿Cuándo llegó al almacén?"],["¿Qué capacidad y color tiene?","¿Cuál es el estado y la licencia?","Necesito material y versión."],["No me digas nada aún.","¿Qué hay sobre esto?","¿Dónde lo conseguiste?"]]}
TEMPL={
"train":["Dime {c} del dispositivo","Necesito saber {c}","¿Cuál es {c} del registro?","Quisiera consultar {c}","Busca {c} de esta pieza"],
"val":["¿Me confirmas {c}?","En la ficha, necesito {c}","Consulta por {c} del aparato"]}
def normal(s):return re.sub(r"[^a-z0-9 ]+"," ","".join(c for c in unicodedata.normalize("NFD",s.lower()) if unicodedata.category(c)!="Mn")).strip()
def bank():
 r=[]
 for split,cues in [("train",TRAIN),("val",VAL)]:
  for k,phrases in cues.items():
   for n,c in enumerate(phrases):
    for j,t in enumerate(TEMPL[split]):r.append(dict(id=f"{split}-{k}-{n}-{j}",split=split,group=f"{k}:{c}",stratum=split,query=t.format(c=c),label=k))
 for k,groups in TEST.items():
  for i,quotes in enumerate(groups):
   for j,q in enumerate(quotes):r.append(dict(id=f"test-{k}-{i}-{j}",split="test",group=f"{k}:test:{i}",stratum=("reformulado","morfologia","semantico_nuevo")[i] if k!="desconocido" else ("fuera_dominio","multicampo","insuficiente")[i],query=q,label=k))
 return r
D=768
def xtext(s):
 s=normal(s);w=s.split();out=np.zeros(D,np.float32)
 terms=["w:"+v for v in w]+["b:"+a+" "+b for a,b in zip(w,w[1:])]
 for v in w:
  v="^"+v+"$"
  for n in (3,4,5):terms.extend("c:"+v[i:i+n] for i in range(max(0,len(v)-n+1)))
 for k in terms:
  h=int.from_bytes(hashlib.blake2s(k.encode(),digest_size=4).digest(),"little");out[h%D]+=1.0
 return np.log1p(out)
def match(q,p):return re.search(r"(?<!\w)"+re.escape(normal(p))+r"(?!\w)",normal(q)) is not None
def lexical(q,lex):
 hits=[CL.index(k) for k,cues in lex.items() if k!="desconocido" and any(match(q,c) for c in cues)]
 return hits[0] if len(hits)==1 else UNK
def soft(l):
 p=np.exp(l-l.max(axis=1,keepdims=True));return p/p.sum(axis=1,keepdims=True)
def errcost(y,p):return np.where(y==p,0,np.where(p==UNK,1,4)).mean()
def decide(p,h):
 a=p.argmax(1);return np.where(p.max(1)>=h,a,UNK)
def score(y,p):
 accepted=p!=UNK;known=y!=UNK;bad=accepted&(p!=y)
 confusion=np.zeros((len(CL),len(CL)),int)
 for a,b in zip(y,p):confusion[a,b]+=1
 f=[2*confusion[i,i]/max(1,confusion[i,:].sum()+confusion[:,i].sum()) for i in range(len(CL))]
 return dict(n=len(y),correct=int((y==p).sum()),accuracy=float((y==p).mean()),macro_f1=float(np.mean(f)),accepted=int(accepted.sum()),accepted_correct=int((accepted&(p==y)).sum()),wrong_accepted=int(bad.sum()),wrong_unknown=int((bad&~known).sum()),known_abstained=int((known&~accepted).sum()),cost=float(errcost(y,p)),confusion=confusion.tolist())
def main():
 pa=argparse.ArgumentParser();pa.add_argument("--out",type=Path,default=Path(__file__).parent/"runs");pa.add_argument("--dataset",type=Path);pa.add_argument("--epochs",type=int,default=120);pa.add_argument("--selftest",action="store_true");a=pa.parse_args()
 if not 1<=a.epochs<=300:pa.error("epochs 1..300")
 rows=[json.loads(l) for l in a.dataset.read_text(encoding="utf-8-sig").splitlines() if l.strip()] if a.dataset else bank()
 assert len({r["id"] for r in rows})==len(rows)
 assert len({normal(r["query"]) for r in rows})==len(rows), "duplicate query"
 groups=collections.defaultdict(set)
 for r in rows:groups[r["group"]].add(r["split"])
 assert all(len(s)==1 for s in groups.values())
 if a.selftest:
  assert lexical("color y estado",BASE)==UNK
  assert lexical("Dime el color",BASE)==CL.index("color")
  assert np.array_equal(xtext("Versión"),xtext("version"))
  print("SELFTEST OK: multi-field, normalization, group isolation, unique queries");return
 out=a.out/("etapa6iii-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S"));out.mkdir(parents=True,exist_ok=False)
 (out/"casos.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")
 start=time.perf_counter();mr=99.;rss=0;logs=[];results=[];decisions=[]
 summary=dict(status="partial",script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),dataset_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest(),platform=platform.platform(),python=platform.python_version(),numpy=np.__version__,features=D,classes=CL,model_language_calls=0,seeds=[21,42,73],models=results)
 def guard():
  nonlocal mr,rss
  mr=min(mr,psutil.virtual_memory().available/2**30);rss=max(rss,psutil.Process().memory_info().rss)
  if mr<.75 or time.perf_counter()-start>120:raise RuntimeError("resource guard")
 def record(name,p,prob=None,extra=None):
  s=score(Y[te],p);s.update(model=name,**(extra or {}));results.append(s)
  strata={}
  for st in sorted({rows[i]["stratum"] for i in ti}):
   m=np.array([rows[i]["stratum"]==st for i in ti]);strata[st]=score(Y[te][m],p[m])
  s["strata"]=strata
  for j,i in enumerate(ti):decisions.append(dict(model=name,id=rows[i]["id"],query=rows[i]["query"],stratum=rows[i]["stratum"],expected=CL[Y[i]],proposed=CL[p[j]],confidence=float(prob[j].max()) if prob is not None else None))
 try:
  guard();Y=np.array([CL.index(r["label"]) for r in rows]);tr,va,te=(np.array([r["split"]==s for r in rows]) for s in ("train","val","test"));ti=np.where(te)[0];summary["counts"]={s:int(m.sum()) for s,m in zip(("train","val","test"),(tr,va,te))}
  record("lexico-E06-II",np.array([lexical(rows[i]["query"],BASE) for i in ti]))
  # Extended lexical baseline is valid only for default synthetic bank: cues from TRAIN, not test.
  if not a.dataset:record("lexico-train",np.array([lexical(rows[i]["query"],TRAIN) for i in ti]))
  features=[];ms=[]
  for r in rows:
   guard();t=time.perf_counter();features.append(xtext(r["query"]));ms.append((time.perf_counter()-t)*1e3)
  X=np.array(features);idf=np.log((1+tr.sum())/(1+(X[tr]>0).sum(0)))+1;X=X*idf;X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-9)
  summary["feature_median_ms"]=float(np.median(ms)); summary["feature_p95_ms"]=float(np.percentile(ms,95))
  # nearest-neighbour with cosine, confidence chosen on validation only
  def knn(v):
   sims=v@X[tr].T;top=np.argsort(-sims,axis=1)[:,:5];ytr=Y[tr];scores=np.stack([np.sum(np.where(ytr[top]==k,np.maximum(np.take_along_axis(sims,top,axis=1),0),0),axis=1) for k in range(len(CL))],axis=1)
   return scores/np.maximum(scores.sum(1,keepdims=True),1e-9)
  grid=[0,.4,.5,.6,.7,.8,.9,.95]
  pv=knn(X[va]);h=min(grid,key=lambda h:(errcost(Y[va],decide(pv,h)),h));pt=knn(X[te]);record("vecino-coseno",decide(pt,h),pt,dict(threshold=h))
  for kind in ("lineal","mlp"):
   for seed in (21,42,73):
    rng=np.random.default_rng(seed);K=len(CL);ye=np.eye(K)[Y[tr]];x=X[tr];y=Y[tr]
    W=rng.normal(0,.04,(D,K if kind=="lineal" else 16));b=np.zeros(W.shape[1])
    if kind=="mlp":W2=rng.normal(0,.12,(16,K));b2=np.zeros(K)
    def logits(x):return x@W+b if kind=="lineal" else np.tanh(x@W+b)@W2+b2
    best=math.inf;params=None;best_ep=0
    for ep in range(1,a.epochs+1):
     guard();p=soft(logits(x));e=(p-ye)/len(x)
     if kind=="lineal":W-=.9*(x.T@e+.0005*W);b-=.9*e.sum(0)
     else:
      h=np.tanh(x@W+b);dh=(e@W2.T)*(1-h*h);W-=.9*(x.T@dh+.0005*W);b-=.9*dh.sum(0);W2-=.9*(h.T@e+.0005*W2);b2-=.9*e.sum(0)
     v=soft(logits(X[va]));loss=float(-np.log(np.maximum(v[np.arange(va.sum()),Y[va]],1e-12)).mean())
     if loss<best:best=loss;best_ep=ep;params={"W":W.copy(),"b":b.copy(),**({"W2":W2.copy(),"b2":b2.copy()} if kind=="mlp" else {})}
     if ep==1 or ep%20==0 or ep==a.epochs:
      rec=dict(kind=kind,seed=seed,epoch=ep,train_nll=float(-np.log(np.maximum(p[np.arange(tr.sum()),y],1e-12)).mean()),val_nll=loss,val_accuracy=float((v.argmax(1)==Y[va]).mean()));logs.append(rec); print(f"{kind} S{seed} EP{ep:03} train={rec['train_nll']:.4f} val={loss:.4f} acc={rec['val_accuracy']:.3f}",flush=True)
    def pred(x):return x@params["W"]+params["b"] if kind=="lineal" else np.tanh(x@params["W"]+params["b"])@params["W2"]+params["b2"]
    lv=pred(X[va]);T=min([.5,.75,1.,1.25,1.5,2.,3.],key=lambda t:float(-np.log(np.maximum(soft(lv/t)[np.arange(va.sum()),Y[va]],1e-12)).mean()))
    pv=soft(lv/T);h=min(grid,key=lambda h:(errcost(Y[va],decide(pv,h)),h));pt=soft(pred(X[te])/T)
    name=f"{kind}-s{seed}";ck=out/(name+".npz");np.savez_compressed(ck,**params,idf=idf,temperature=T,threshold=h,classes=CL)
    times=[]
    for i in ti:
     t=time.perf_counter();v=xtext(rows[i]["query"])*idf;v=v/max(np.linalg.norm(v),1e-9);decide(soft(pred(v.reshape(1,-1))/T),h);times.append((time.perf_counter()-t)*1000)
    record(name,decide(pt,h),pt,dict(raw=score(Y[te],pt.argmax(1)),parameters=sum(p.size for p in params.values()),temperature=T,threshold=h,best_epoch=best_ep,checkpoint_bytes=ck.stat().st_size,checkpoint_sha256=hashlib.sha256(ck.read_bytes()).hexdigest(),inference_median_ms=float(np.median(times)),inference_p95_ms=float(np.percentile(times,95))))
  summary["status"]="complete"
 except BaseException as e:summary["error"]=str(e);raise
 finally:
  summary.update(wall_s=time.perf_counter()-start,ram_available_min_gib=mr,python_rss_max_mib=rss/2**20)
  (out/"resumen.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
  (out/"decisiones.jsonl").write_text("".join(json.dumps(d,ensure_ascii=False)+"\n" for d in decisions),encoding="utf-8")
  if logs:
   with (out/"epocas.csv").open("w",encoding="utf-8",newline="") as f:w=csv.DictWriter(f,fieldnames=list(logs[0]));w.writeheader();w.writerows(logs)
  lines=["# E06-III · La palabra que faltaba",f"Estado: {summary['status']}; sin SLM. Solo clasificación, no respuestas factuales.","","| Modelo | Aciertos | Propuestas correctas | Propuestas erróneas | Abstenciones conocidas | Coste |","|---|---:|---:|---:|---:|---:|"]
  for s in results:lines.append(f"| {s['model']} | {s['correct']}/{s['n']} | {s['accepted_correct']} | {s['wrong_accepted']} | {s['known_abstained']} | {s['cost']:.3f} |")
  lines+=["","## Decisiones de test"]
  for d in decisions:lines.append(f"- {d['model']} {d['id']} [{d['stratum']}] {d['query']} => {d['proposed']} (objetivo {d['expected']}, confianza {d['confidence']})")
  (out/"LECTURA.md").write_text("\n".join(lines),encoding="utf-8");print("REGISTRO",out,summary["status"],flush=True)
if __name__=="__main__":main()
