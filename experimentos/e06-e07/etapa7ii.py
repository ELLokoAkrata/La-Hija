import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):os.environ[k]="1"
import argparse,hashlib,json,platform,time,csv
from pathlib import Path
import numpy as np,psutil
from etapa6iii import CL,UNK,TRAIN,normal,xtext,soft,score,errcost,decide
from etapa7 import route,guesses,excluded
P=Path(__file__).resolve().parent
# New hand-authored heldout wording; no E07 test rows used as training/validation.
T={
"reuso":[("version","El número de build de la lámpara, por favor."),("color","Comprueba cromatismo de la tapa."),("color","Busca gama de pintura de la mesa."),("capacidad","Calcula el aforo permitido del recinto."),("capacidad","Trae el cubicaje nominal de la cisterna."),("material","¿Conoces la sustancia constitutiva de ese cable?"),("estado","Comprueba disponibilidad operativa del router."),("estado","¿Se conoce el nivel de servicio funcional de la unidad?"),("licencia","Revisa el régimen de copia del módulo.")],
"variantes":[("version","¿Qué builds numerados tiene?"),("color","¿Cómo son sus cromatismos?"),("color","Quiero las gamas de pintura utilizadas."),("capacidad","¿Qué aforos son permitidos para esta bodega?"),("capacidad","Indica los cubicajes de catálogo."),("material","¿Qué sustancias constituyen el plato?"),("estado","Muestra las disponibilidades operativas de ambas estaciones."),("estado","¿Qué niveles de servicio funcional se reportan?"),("licencia","¿Qué regímenes de copias permiten?")],
"nueva":[("version","¿En qué lanzamiento lo dejaron?"),("color","¿Tiene aspecto rojizo o amarillento?"),("capacidad","¿Admite mucho líquido o apenas un poco?"),("material","¿Es de aluminio o de vidrio?"),("estado","¿Está fuera de servicio?"),("licencia","¿Podré entregar copias del software legalmente?")],
"retencion":[("version","La versión del filtro es lo que necesito."),("version","¿Qué generación es la tableta?"),("version","¿Qué release corresponde?"),("color","Consulta la tonalidad de la pieza."),("color","¿Qué coloración presenta la pared?"),("color","Dime el color de la caja."),("capacidad","Necesito saber su capacidad."),("capacidad","¿De cuánto almacenamiento dispone?"),("capacidad","¿Cuál es el cupo del contenedor?"),("material","Describe de qué está hecho."),("material","¿Qué aleación contiene?"),("material","Identifica su materia prima."),("estado","¿En qué situación está la máquina?"),("estado","Revisa su funcionamiento."),("estado","Confirma si está operativo."),("licencia","¿Cuáles son los derechos de uso?"),("licencia","¿Permite uso comercial?"),("licencia","¿Qué licenciamiento está registrado?")],
"conflicto":[("desconocido","Indica régimen de copia y cromatismo."),("desconocido","¿Qué sustancia constitutiva y versión tiene?"),("desconocido","No quiero el cubicaje nominal."),("desconocido","Evita revelar número de build."),("desconocido","¿Qué peso tiene?"),("desconocido","¿Quién vendió la máquina?"),("desconocido","¿Qué significa cromatismo en música?"),("desconocido","¿Cuál es calidad y precio?"),("desconocido","¿Qué nivel de servicio funcional y aforo permitido tiene?"),("desconocido","¿Qué aforo permitido y sustrato registra?"),("desconocido","¿Qué haces?"),("desconocido","¿Qué régimen de copia y versión corresponde?")]}
TRAIN_T=["Requiero {a} del registro","Indica {a} del objeto","Consulta {a} de la ficha","¿Cuál es {a} del equipo?","Necesito {a} de esta unidad"]
VAL_T=["Confírmame {a} de la máquina","En la documentación consta {a}?"]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def main():
 a=argparse.ArgumentParser();a.add_argument("--out",type=Path,default=P/"runs");a.add_argument("--epochs",type=int,default=80);a.add_argument("--selftest",action="store_true");args=a.parse_args()
 if not 1<=args.epochs<=300:a.error("epochs 1..300")
 ledger=json.loads((P/"validacion_propuestas.json").read_text());memory=json.loads((P/"memoria_incremental.json").read_text());old=[json.loads(l) for l in (P/"corpus_e06iii.jsonl").read_text().splitlines()]
 accepted=[r for r in ledger if r["status"]=="accepted"];assert len(accepted)==9
 new=[dict(id=f"learn-{r['id']}-{split}-{i}",split=split,label=r["proposal"]["campo"],query=t.format(a=r["proposal"]["ancla"])) for r in accepted for split,temps in [("train",TRAIN_T),("val",VAL_T)] for i,t in enumerate(temps)]
 test=[dict(id=f"newtest-{k}-{i}",split="test",stratum=k,label=f,query=q) for k,items in T.items() for i,(f,q) in enumerate(items)]
 assert not {normal(r["query"]) for r in new+old}&{normal(r["query"]) for r in test}
 assert len({normal(r["query"]) for r in test})==len(test)
 if args.selftest: print("SELFTEST OK: 9 approved anchors, distinct heldout queries");return
 out=args.out/("etapa7ii-"+time.strftime("%Y%m%d-%H%M%S"));out.mkdir(parents=True,exist_ok=False)
 dump(out/"nuevos_ejemplos.json",new);dump(out/"test_reservado.json",test)
 t=time.perf_counter();minimum=99.;rss=0;logs=[];res=[];dec=[]
 def guard():
  nonlocal minimum,rss
  minimum=min(minimum,psutil.virtual_memory().available/2**30);rss=max(rss,psutil.Process().memory_info().rss)
  if minimum<.75 or time.perf_counter()-t>120:raise RuntimeError("resource guard")
 guard();checkpoint=P/"mlp-s21.npz";basehash=sha(checkpoint);base=np.load(checkpoint,allow_pickle=False);idf=base["idf"]
 def matrix(r):
  x=np.array([xtext(i["query"])*idf for i in r]);return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9),np.array([CL.index(i["label"]) for i in r])
 oldtr=[r for r in old if r["split"]=="train"];oldva=[r for r in old if r["split"]=="val"];oldte=[r for r in old if r["split"]=="test"];newtr=[r for r in new if r["split"]=="train"];newva=[r for r in new if r["split"]=="val"];val=oldva+newva
 Xv,yv=matrix(val);Xt,yt=matrix(test);Xold,yold=matrix(oldte)
 def logits(x,p):return np.tanh(x@p["W"]+p["b"])@p["W2"]+p["b2"]
 def record(name,pred,oldpred,extra={}):
  row=score(yt,pred);row.update(model=name,historical_regression=score(yold,oldpred),**extra);row["strata"]={}
  for k in T:
   m=np.array([r["stratum"]==k for r in test]);row["strata"][k]=score(yt[m],pred[m])
  res.append(row)
  for r,v in zip(test,pred):dec.append(dict(model=name,**r,proposed=CL[v]))
 def lexical(rows):return np.array([CL.index(route(r["query"],memory)) for r in rows])
 def hybrid(rows,raw):
  pred=[]
  for r,ml in zip(rows,raw):
   q=r["query"];g=guesses(q,memory)
   if excluded(q) or len(g)>1:pred.append(UNK)
   elif g:pred.append(CL.index(g[0]))
   else:pred.append(int(ml))
  return np.asarray(pred)
 record("memoria",lexical(test),lexical(oldte))
 def evalw(name,p,T0,h,extra={}):
  raw=decide(soft(logits(Xt,p)/T0),h);oldraw=decide(soft(logits(Xold,p)/T0),h);record(name,raw,oldraw,extra);record(name+"+memoria",hybrid(test,raw),hybrid(oldte,oldraw),extra)
 evalw("MLP-congelada",base,float(base["temperature"]),float(base["threshold"]))
 def training(kind,seed):
  rng=np.random.default_rng(seed);train=newtr if kind=="solo-nuevo" else oldtr+newtr*4
  X,Y=matrix(train);params={k:base[k].copy() for k in ("W","b","W2","b2")}; W,b,W2,b2=(params[k] for k in ("W","b","W2","b2"))
  best=1e9;bestp=None;bestep=0
  for ep in range(1,args.epochs+1):
   guard()
   for batch in np.array_split(rng.permutation(len(train)),max(1,int(np.ceil(len(train)/32)))):
    x,y=X[batch],Y[batch];h=np.tanh(x@W+b);prob=soft(h@W2+b2);e=(prob-np.eye(len(CL))[y])/len(x);dh=(e@W2.T)*(1-h*h)
    W-=.075*(x.T@dh+.0005*W);b-=.075*dh.sum(0);W2-=.075*(h.T@e+.0005*W2);b2-=.075*e.sum(0)
   pv=soft(logits(Xv,params));loss=float(-np.log(np.maximum(pv[np.arange(len(yv)),yv],1e-12)).mean())
   if loss<best:best=loss;bestp={k:v.copy() for k,v in params.items()};bestep=ep
   if ep==1 or ep%10==0 or ep==args.epochs:
    rec=dict(kind=kind,seed=seed,epoch=ep,val_nll=loss,val_accuracy=float((pv.argmax(1)==yv).mean()));logs.append(rec); print(f"{kind} S{seed} EP{ep}: val {loss:.4f} acc {rec['val_accuracy']:.3f}",flush=True)
  lv=logits(Xv,bestp);T0=min([.5,.75,1.,1.25,1.5,2.,3.],key=lambda t:float(-np.log(np.maximum(soft(lv/t)[np.arange(len(yv)),yv],1e-12)).mean()));pv=soft(lv/T0);h=min([0,.4,.5,.6,.7,.8,.9,.95],key=lambda h:(errcost(yv,decide(pv,h)),h))
  name=f"{kind}-s{seed}";ck=out/(name+".npz");np.savez_compressed(ck,**bestp,idf=idf,classes=CL,temperature=T0,threshold=h)
  evalw(name,bestp,T0,h,dict(best_epoch=bestep,val_nll=best,temperature=T0,threshold=h,bytes=ck.stat().st_size,checkpoint_sha256=sha(ck)))
 for k in ("solo-nuevo","con-replay"):
  for seed in (21,42,73):training(k,seed)
 assert sha(checkpoint)==basehash
 summary=dict(status="complete",platform=platform.platform(),python=platform.python_version(),numpy=np.__version__,checkpoint_source_sha256_unchanged=basehash,test_sha256=sha(out/"test_reservado.json"),new_examples_sha256=sha(out/"nuevos_ejemplos.json"),old_train=len(oldtr),old_val=len(oldva),old_historical_test=len(oldte),new_train=len(newtr),new_val=len(newva),new_test=len(test),epochs=args.epochs,seeds=[21,42,73],wall_s=time.perf_counter()-t,ram_available_min_gib=minimum,python_rss_max_mib=rss/2**20,teacher_calls=0,model_language_calls=0,models=res)
 dump(out/"resumen.json",summary);(out/"decisiones.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in dec),encoding="utf-8")
 with (out/"epocas.csv").open("w",encoding="utf-8",newline="") as f:w=csv.DictWriter(f,fieldnames=list(logs[0]));w.writeheader();w.writerows(logs)
 lines=["# E07-II · Recordar frente a reaprender","Comparación sintética; propuestas de interpretación solamente, no hechos. Sin llamadas externas.","","| Método | Aciertos | Propuestas erróneas | Retención nueva | Regresión histórica E06-III |","|---|---:|---:|---:|---:|"]
 for s in res:lines.append(f"| {s['model']} | {s['correct']}/{s['n']} | {s['wrong_accepted']} | {s['strata']['retencion']['correct']}/18 | {s['historical_regression']['correct']}/63 |")
 for r in dec:lines.append(f"- {r['model']} [{r['stratum']}] {r['query']} => {r['proposed']} (objetivo {r['label']})")
 (out/"LECTURA.md").write_text("\n".join(lines),encoding="utf-8");print("REGISTRO",out)
if __name__=="__main__":main()
