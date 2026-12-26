"""E06-II: independent text-query benchmark; no SLM calls, no private corpus."""
import argparse, datetime, hashlib, json, os, re, sqlite3, time, csv, platform
from pathlib import Path
from etapa6 import A, COST, norm, tokens, train, predict, sm, stats, np, psutil, ram
ROOT=Path(__file__).resolve().parent
FIELDS={
 "version":("version","edicion","release","revision"),
 "color":("color","tono","pigmento"),
 "capacidad":("capacidad","volumen","litros"),
 "material":("material","fabricado","composicion"),
 "estado":("estado","funciona","situacion"),
 "licencia":("licencia","permiso","licenciamiento")}
VALUES={"version":("1.2","2.0"),"color":("azul","ocre"),"capacidad":("16 L","22 L"),"material":("cobre","acero"),"estado":("operativo","detenido"),"licencia":("GPL-3.0","MIT")}
NAMES="radio sensor reloj mural archivo prisma lampara rueda consola puente mapa proyector cable antena caja filtro torno horno tableta disco grabador pliego lente brujula tambor motor llave banco teclado carpeta".split()
# Wording held out across group splits; some lexical aliases are unseen by parser.
PHRASES={
 "train":("Dime la {f} de {a}","Cual es el {f} de {a}","Resume las caracteristicas de {a}","No me digas el {f} de {a}","Que {f} tiene {a}","Dime algo de {a}"),
 "val":("Necesito conocer {f} del {a}","Podrias indicar {f} de {a}","Explica las propiedades de {a}","Sin decir {f} de {a}","Consulta {f} para {a}","Que sabes de {a}"),
 "test":("Me interesa {f} en {a}","Averigua el {f} que tiene {a}","Sintetiza lo que sabemos acerca de {a}","Evita revelar {f} de {a}","Cuentame el {f} del {a}","Hay algo registrado sobre {a}?")}
SYN_TERMS={"version":("edicion","release","tirada"),"color":("tono","pigmento","cromatismo"),"capacidad":("volumen","litros","cubicaje"),"material":("fabricado","composicion","sustancia"),"estado":("situacion","funciona","condicion"),"licencia":("permiso","licenciamiento","regimen")}
F=("entities","fields","synthesis","negation","active_count","confirmed","distinct","historical","hits","hit_entities","hit_fields","top_score","margin","query_terms","unknown_field","literal_id","alias_match","near_alias","unverified","any_exact_active")
def bank():
 rows=[]
 for i,name in enumerate(NAMES):
  s="train" if i<18 else "val" if i<24 else "test"; p=PHRASES[s]; f=list(FIELDS)[i%6]; v,w=VALUES[f]; alias=f"{name} nebula {i+101}"; e=f"NX-{510+i}"; other=f"NX-{910+i}"; alt=f"{name} eclipse {i+101}"
  for j,kind in enumerate(("literal","alias","paraphrase","conflict","unverified","retired","missing","ambiguous","synthesis","negated","underspecified","unknown")):
   rid=f"h{i:02}-{j:02}"
   def doc(k,eid,a,field,value,verified=True,active=True):return dict(id=f"{rid}-R{k}",entity=eid,alias=a,field=field,value=value,verified=verified,active=active,text=f"Ficha {eid} {a}. {field}: {value}.")
   d=[doc(1,e,alias,f,v),doc(8,other,alt,"nota","auxiliar")]
   q=p[0].format(f=f,a=e); y="DIRECTA";value=v
   if kind=="alias":q=p[1].format(f=f,a=alias)
   elif kind=="paraphrase":q=p[4].format(f=SYN_TERMS[f][("train","val","test").index(s)],a=alias)
   elif kind=="conflict":q=p[1].format(f=f,a=alias);d.append(doc(2,e,alias,f,w));y="CONTRASTAR";value=None
   elif kind=="unverified":q=p[0].format(f=f,a=e);d[0]["verified"]=False;y="CONTRASTAR";value=None
   elif kind=="retired":q=p[1].format(f=f,a=alias);d.append(doc(2,e,alias,f,w,active=False))
   elif kind=="missing":q=p[0].format(f="peso",a=e);y="ABSTENER";value=None
   elif kind=="ambiguous":q=p[4].format(f=f,a=name);d.append(doc(2,other,alt,f,w));y="AMPLIAR";value=None
   elif kind=="synthesis":q=p[2].format(a=alias);d.append(doc(2,e,alias,"nota","documentado"));y="VOZ";value=None
   elif kind=="negated":q=p[3].format(f=f,a=alias);y="ABSTENER";value=None
   elif kind=="underspecified":q=p[5].format(a=alias);y="AMPLIAR";value=None
   elif kind=="unknown":q=p[0].format(f=f,a=f"objeto fantasma {i+700}");y="ABSTENER";value=None
   rows.append(dict(id=rid,group=f"h{i:02}",split=s,scenario=kind,query=q,records=d,expected_action=y,expected_value=value))
 return rows
def word(t):return set(re.findall(r"[a-z0-9]+",norm(t)))
def hit(q,p):return bool(re.search(r"(?<!\w)"+re.escape(norm(p))+r"(?!\w)",norm(q)))
def observe(c,rich=True):
 q=c["query"]; docs=c["records"]; ids={d["entity"] for d in docs if hit(q,d["entity"])}
 aliases={d["entity"] for d in docs if rich and hit(q,d["alias"])}
 ents=ids|aliases
 fields={f for f, synonyms in FIELDS.items() if any(hit(q,w) for w in (synonyms if rich else (f,)))}
 # Explicit known unsupported field is distinct from missing field.
 unknown=any(hit(q,w) for w in ("peso","precio","fecha"))
 syn=any(hit(q,w) for w in (("resume","explica","sintetiza") if rich else ("resume",)))
 neg=any(hit(q,w) for w in (("no me digas","sin decir","evita revelar") if rich else ("no me digas",)))
 near={d["entity"] for d in docs if word(d["alias"])&word(q)-{"nebula","eclipse"}} if rich else set()
 selected=[d for d in docs if len(ents)==1 and d["entity"] in ents]
 active=[d for d in selected if d["field"] in fields and d["active"]]
 vals=set(d["value"] for d in active); verified=[d for d in active if d["verified"]]
 # Actual FTS search: record ids/aliases/field/value are indexed. Expand query by known field.
 con=sqlite3.connect(":memory:")
 try:
  con.execute("CREATE VIRTUAL TABLE rec USING fts5(id UNINDEXED,body,tokenize='unicode61 remove_diacritics 2')")
  con.executemany("INSERT INTO rec VALUES(?,?)",[(d["id"],d["text"]) for d in docs])
  ts=sorted(tokens(q)|fields); hits=con.execute("SELECT id,bm25(rec,0,1) FROM rec WHERE rec MATCH ? ORDER BY 2,id LIMIT 4",(" OR ".join('"'+t+'"' for t in ts),)).fetchall() if ts else []
 finally:con.close()
 lookup={d["id"]:d for d in docs}; found=[lookup[r[0]] for r in hits]; scores=[max(0,-r[1]) for r in hits]
 exact= len(ents)==1 and len(fields)==1 and not unknown and not neg and not syn
 direct=exact and len(vals)==1 and bool(verified)
 conflict=exact and len(vals)>1; unconfirmed=exact and bool(active) and not verified
 voice=len(ents)==1 and syn and not neg and any(d["active"] and d["verified"] for d in selected)
 clarify=not neg and not unknown and ((len(ents)>1) or (not ents and len(near)>0) or (len(ents)==1 and not fields and not syn))
 g=dict(direct=direct,value=verified[0]["value"] if direct else None,conflict=conflict,unconfirmed=unconfirmed,voice=voice,clarify=clarify,neg=neg,entities=sorted(ents),fields=sorted(fields),candidates=[d["id"] for d in found],near=sorted(near))
 x=[len(ents),len(fields),syn,neg,len(active),len(verified),len(vals),sum(not d["active"] for d in selected),len(found),len({d["entity"] for d in found}),sum(d["field"] in fields for d in found),scores[0] if scores else 0,scores[0]-scores[1] if len(scores)>1 else 0,len(ts),unknown,bool(ids),bool(aliases),len(near),unconfirmed,any(d["active"] for d in selected)]
 return np.array(x,float),g
def rule(g):
 if g["neg"]:return 4
 if g["conflict"] or g["unconfirmed"]:return 2
 if g["direct"]:return 0
 if g["voice"]:return 3
 if g["clarify"]:return 1
 return 4
def safe(v,g):
 if g["neg"]:return 4
 if g["conflict"] or g["unconfirmed"]:return 2
 if v==0 and not g["direct"]:return 1 if g["clarify"] else 4
 if v==3 and not g["voice"]:return 1 if g["clarify"] else 4
 return int(v)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,default=ROOT/"runs");ap.add_argument("--dataset",type=Path);ap.add_argument("--epochs",type=int,default=100);ap.add_argument("--selftest",action="store_true");a=ap.parse_args()
 if not 1<=a.epochs<=300:ap.error("epochs 1..300")
 rows=[json.loads(l) for l in a.dataset.read_text(encoding="utf-8-sig").splitlines() if l.strip()] if a.dataset else bank()
 groups={};seen=set()
 for r in rows:
  assert r["id"] not in seen and r["expected_action"] in A;seen.add(r["id"]);groups.setdefault(r["group"],set()).add(r["split"])
 assert all(len(v)==1 for v in groups.values())
 if a.selftest:
  checks={r["scenario"]:observe(r)[1] for r in rows[:12]}
  assert checks["literal"]["direct"] and checks["retired"]["direct"] and checks["conflict"]["conflict"] and checks["unverified"]["unconfirmed"] and checks["negated"]["neg"] and not checks["ambiguous"]["direct"]
  assert safe(0,checks["negated"])==4 and safe(0,checks["conflict"])==2
  print("SELFTEST OK: literal, retired, conflict, unconfirmed, negation, ambiguity");return
 out=a.out/("etapa6ii-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S"));out.mkdir(parents=True,exist_ok=False)
 raw=json.dumps(rows,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode();(out/"casos.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")
 t=time.perf_counter();minimum=ram();rss=0;logs=[];decisions=[];summary=dict(status="partial",dataset_canonical_sha256=hashlib.sha256(raw).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),environment=platform.platform(),python=platform.python_version(),numpy=np.__version__,sqlite=sqlite3.sqlite_version,features=F,seeds=[21,42,73],epochs=a.epochs,model_language_calls=0,models=[])
 def guard():
  nonlocal minimum,rss
  av=ram();minimum=min(minimum,av);rss=max(rss,psutil.Process().memory_info().rss)
  if av<.75 or time.perf_counter()-t>120:raise RuntimeError("RAM/time guard")
 def record(name,indices,pred,go,probs=None):
  yy=Y[indices];bad=0;good=0
  for k,i in enumerate(indices):
   r=rows[i];g=go[i];v=int(pred[k]);answer=g["value"] if v==0 else None
   if v==0:
    if yy[k]!=0 or answer!=r["expected_value"]:bad+=1
    else:good+=1
   decisions.append(dict(model=name,id=r["id"],query=r["query"],scenario=r["scenario"],expected=A[yy[k]],route=A[v],expected_value=r["expected_value"],direct_value=answer,candidates=g["candidates"],entities=g["entities"],fields=g["fields"],probabilities=dict(zip(A,map(float,probs[k]))) if probs is not None else None))
  p=np.eye(len(A))[pred] if probs is None else probs
  st=stats(yy,p,pred);return dict(model=name,accuracy=st["accuracy"],macro_f1=st["macro_f1"],cost=st["cost_simulated"],wrong_direct=bad,correct_direct=good,confusion=st["confusion"])
 try:
  rich=[];literal=[];ms=[]
  for r in rows:
   guard();s=time.perf_counter();rich.append(observe(r));ms.append((time.perf_counter()-s)*1000);literal.append(observe(r,False))
  X=np.array([x for x,g in rich]);G=[g for x,g in rich];L=[g for x,g in literal];Y=np.array([A.index(r["expected_action"]) for r in rows]);masks={s:np.array([r["split"]==s for r in rows]) for s in ("train","val","test")};tr,va,te=(masks[s] for s in ("train","val","test"));ids=np.where(te)[0];mu=X[tr].mean(0);scale=X[tr].std(0);scale[scale<1e-8]=1;Z=(X-mu)/scale
  summary["counts"]={s:int(m.sum()) for s,m in masks.items()};summary["fts_parse_median_ms"]=float(np.median(ms))
  for name,gs in (("regla-literal",L),("regla-enriquecida",G)):
   summary["models"].append(record(name,ids,np.array([safe(rule(gs[i]),G[i]) for i in ids]),G))
  for kind in ("lineal","mlp"):
   for seed in (21,42,73):
    w,ep=train(Z[tr],Y[tr],Z[va],Y[va],seed,a.epochs,kind,guard,logs)
    lv=predict(Z[va],w);yv=Y[va];tt=min((.5,.75,1,1.25,1.5,2,3),key=lambda z:float(-np.log(np.maximum(sm(lv/z)[np.arange(len(yv)),yv],1e-12)).mean()));pv=sm(lv/tt);vi=np.where(va)[0]
    threshold=min((0,.4,.5,.6,.7,.8,.9),key=lambda h:(float(COST[yv,np.array([safe(int(v.argmax()) if v.max()>=h else 4,G[i]) for v,i in zip(pv,vi)])].mean()),h))
    probs=sm(predict(Z[te],w)/tt);pred=np.array([safe(int(v.argmax()) if v.max()>=threshold else 4,G[i]) for v,i in zip(probs,ids)]);name=f"{kind}-s{seed}"
    ck=out/(name+".npz");np.savez_compressed(ck,**w,mean=mu,scale=scale,temperature=tt,threshold=threshold,features=F,actions=A)
    row=record(name,ids,pred,G,probs);row.update(raw=stats(Y[te],probs),parameters=sum(v.size for v in w.values()),best_epoch=ep,temperature=tt,threshold=threshold,checkpoint_bytes=ck.stat().st_size,checkpoint_sha256=hashlib.sha256(ck.read_bytes()).hexdigest());summary["models"].append(row)
  summary["status"]="complete"
 except BaseException as e:summary["error"]=str(e);raise
 finally:
  summary.update(wall_s=time.perf_counter()-t,ram_available_sampled_min_gib=minimum,python_rss_sampled_max_mib=rss/2**20)
  (out/"resumen.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
  (out/"decisiones.jsonl").write_text("".join(json.dumps(d,ensure_ascii=False)+"\n" for d in decisions),encoding="utf-8")
  if logs:
   with (out/"epocas.csv").open("w",encoding="utf-8",newline="") as f:w=csv.DictWriter(f,fieldnames=list(logs[0]));w.writeheader();w.writerows(logs)
  lines=["# E06-II · Lo que la consulta no dice",f"Estado: {summary['status']}. Sin SLM. Banco sintetico independiente.","","| Metodo | Acierto | Macro-F1 | Directas correctas | Incorrectas | Coste sintetico |","|---|---:|---:|---:|---:|---:|"]
  for m in summary["models"]:lines.append(f"| {m['model']} | {m['accuracy']:.3f} | {m['macro_f1']:.3f} | {m['correct_direct']} | {m['wrong_direct']} | {m['cost']:.3f} |")
  lines+=["","## Registro legible (test)"]
  for d in decisions:lines.append(f"- {d['model']} / {d['id']} [{d['scenario']}] {d['query']} => {d['route']} (objetivo {d['expected']}); valor {d['direct_value']!r}; candidatos {d['candidates']}")
  (out/"LECTURA.md").write_text("\n".join(lines),encoding="utf-8");print("REGISTRO",out,summary["status"],flush=True)
if __name__=="__main__":main()
