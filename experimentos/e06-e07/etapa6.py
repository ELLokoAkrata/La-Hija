"""E06 pilot: train and compare tiny decision routers offline.
Synthetic structured query/receipt world, not language generation or real-world verification.
"""
import argparse, csv, datetime, hashlib, json, os, re, sqlite3, statistics, time, unicodedata
from pathlib import Path
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):os.environ[k]="1"
import psutil
def ram():return psutil.virtual_memory().available/2**30
if ram()<.75:raise SystemExit("RAM libre < .75 GiB: no iniciar")
import numpy as np
ROOT=Path(__file__).resolve().parent
A=("DIRECTA","AMPLIAR","CONTRASTAR","VOZ","ABSTENER")
F=("id_presente","intencion_sintesis","reg_exactos","campos_exactos_activos","valores_exactos_activos","confirmados_exactos","retrasados_exactos","fts_hits","fts_campo","fts_confirmados","fts_activos","fts_score","fts_margen","longitud","alias_reconocido")
COST=np.array([[0,1,1,4,3],[8,0,2,4,3],[12,2,0,5,3],[9,2,2,0,3],[12,1,2,6,0]],dtype=np.float64)
def norm(t):return "".join(x for x in unicodedata.normalize("NFD",t.lower()) if unicodedata.category(x)!="Mn")
def tokens(t):return set(re.findall(r"\b[a-z0-9]{3,}\b",norm(t)))-set("cual cual es para que con del los las una como sobre este esta cuanto cuyo".split())
def quote(t):return '"'+t.replace('"','""')+'"'
def now():return datetime.datetime.now().astimezone().isoformat()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def demo():
    rng=np.random.default_rng(261226)
    # Distinct groups: each contains seven scenarios, no cross-split entity or document.
    subjects=["linterna","brujula","bitacora","reloj","mural","motor","radio","archivo","grabador","caja","pliego","prisma","sensor","estacion","deposito","disco","cuaderno","puente","llave","cable","antena","torno","lector","mapa","banco","tablero","carrete","horno","proyector","filtro","lampara","rueda","tarjeta","pantalla","nodo","consola"]
    fields=["version","color","estado","capacidad","material","licencia"]
    values=[("1.4","1.6"),("ocre","verde"),("operativo","detenido"),("16 L","18 L"),("cobre","acero"),("GPL-3.0","MIT")]
    cases=[]
    for g,sub in enumerate(subjects):
        group=f"g{g:02}"; split="train" if g<24 else "val" if g<30 else "test"
        field=fields[g%6];v1,v2=values[g%6];alias=f"{sub} delta {g+1}"; eid=f"ITEM-{400+g}"
        for i in range(8):
            kind=("exacto","contradiccion","no_confirmado","ausente","alias","sintesis","version","irrelevante")[i]
            id0=f"{group}-{i:02}"; q={"entity_id":eid,"field":field,"intent":"fact","text":f"¿Cuál es {field} de {eid}?"}
            def rec(num,e,alias,field,value,verified=True,active=True):
                return dict(id=f"{id0}-R{num}",entity=e,alias=alias,field=field,value=value,verified=verified,active=active,text=f"Registro {e}. El {alias} tiene {field}: {value}.")
            records=[rec(1,eid,alias,field,v1)]; action="DIRECTA"; expected=v1
            if kind=="contradiccion":
                records.append(rec(2,eid,alias,field,v2,verified=bool(g%2)));action="CONTRASTAR";expected=None
            elif kind=="no_confirmado":
                records=[rec(1,eid,alias,field,v1,False)];action="CONTRASTAR";expected=None
            elif kind=="ausente":
                records=[rec(1,eid,alias,"peso","desconocido",False,False)];action="ABSTENER";expected=None
            elif kind=="alias":
                q["entity_id"]=None;q["text"]=f"¿Cuál es {field} del {alias}?";action="AMPLIAR";expected=None
                # Weak textual evidence but alias catalogue enables controlled lookup.
                records[0]["text"]=f"Ficha {eid}; {field} registrado: {v1}."
            elif kind=="sintesis":
                q["intent"]="synthesis";q["text"]=f"Explica las características de {eid} y sus implicaciones."
                records.append(rec(2,eid,alias,"estado","documentado"));action="VOZ";expected=None
            elif kind=="version":
                # Old contradictory receipt explicitly retired; do not suppress unresolved active conflict.
                records.append(rec(2,eid,alias,field,v2,active=False));action="DIRECTA"
            elif kind=="irrelevante":
                q["entity_id"]=None;q["text"]=f"¿Cual es {field} de la entidad desconocida zafiro {g+1}?";records=[rec(1,f"DIST-{g}",f"producto auxiliar {g}",field,v1)];action="ABSTENER";expected=None
            # Distractors varying by group and case, some share generic words/field.
            for j in range(int(rng.integers(1,4))):
                records.append(rec(10+j,f"OTRO-{g}-{j}",f"reserva {sub}",fields[(g+j+1)%6],str(rng.integers(2,50)),bool(rng.integers(0,2)),bool(rng.integers(0,2))))
            rng.shuffle(records)
            cases.append(dict(id=id0,group=group,split=split,query=q,records=records,expected_action=action,expected_value=expected))
    return cases
def validate(rows):
    assert len(set(r["id"] for r in rows))==len(rows)
    groups={}
    for r in rows:
        assert r["split"] in ("train","val","test") and r["expected_action"] in A
        groups.setdefault(r["group"],set()).add(r["split"])
        assert isinstance(r["query"],dict) and isinstance(r["records"],list)
    assert all(len(x)==1 for x in groups.values())
    assert all(any(r["split"]==s for r in rows) for s in ("train","val","test"))
def observable(case):
    # Only query/records. Gold labels NEVER used in feature extraction.
    q=case["query"];docs=case["records"];qtext=q["text"];field=q["field"];eid=q.get("entity_id")
    exact=[d for d in docs if eid and d["entity"]==eid];active=[d for d in exact if d["field"]==field and d["active"]]
    vals=sorted(set(str(d["value"]) for d in active));confirmed=[d for d in active if d["verified"]]
    direct=confirmed[0]["value"] if len(vals)==1 and confirmed else None
    alias=any(d["alias"] and norm(d["alias"]) in norm(qtext) and d["active"] and d["field"]==field for d in docs)
    con=sqlite3.connect(":memory:")
    try:
        con.execute("CREATE VIRTUAL TABLE docs USING fts5(id UNINDEXED,body,tokenize='unicode61 remove_diacritics 2')")
        con.executemany("INSERT INTO docs VALUES(?,?)",[(d["id"],d["text"]) for d in docs]);ts=sorted(tokens(qtext))
        hits=con.execute("SELECT id,bm25(docs,0,1) AS score FROM docs WHERE docs MATCH ? ORDER BY score,id LIMIT 3",(" OR ".join(quote(w) for w in ts),)).fetchall() if ts else []
    finally:con.close()
    lookup={d["id"]:d for d in docs};candidates=[lookup[r[0]] for r in hits]
    score=[max(0.,-float(r[1])) for r in hits]
    x=[float(bool(eid)),float(q["intent"]=="synthesis"),len(exact),len(active),len(vals),len(confirmed),sum(d["field"]==field and not d["active"] for d in exact),len(hits),sum(d["field"]==field for d in candidates),sum(d["verified"] for d in candidates),sum(d["active"] for d in candidates),score[0] if score else 0,score[0]-score[1] if len(score)>1 else score[0] if score else 0,len(ts),float(alias)]
    # Hard authorization: direct answer only if exact, active, confirmed and unique.
    direct_ok=direct is not None and q["intent"]=="fact"
    guard={"direct_ok":direct_ok,"direct_value":direct if direct_ok else None,"conflict":len(vals)>1,"exact_unverified":bool(active and not confirmed),"valid_synthesis":q["intent"]=="synthesis" and any(d["verified"] and d["active"] for d in exact),"alias":alias}
    return np.array(x,dtype=np.float64),guard,[r[0] for r in hits]
def rule(x,g):
    if g["conflict"] or g["exact_unverified"]:return A.index("CONTRASTAR")
    if g["direct_ok"]:return A.index("DIRECTA")
    if g["valid_synthesis"]:return A.index("VOZ")
    if g["alias"]:return A.index("AMPLIAR")
    return A.index("ABSTENER")
def safe_route(pred,g):
    if g["conflict"] or g["exact_unverified"]:return A.index("CONTRASTAR")
    if pred==A.index("DIRECTA") and not g["direct_ok"]:return A.index("ABSTENER")
    if pred==A.index("VOZ") and not g["valid_synthesis"]:return A.index("ABSTENER")
    return int(pred)
def sm(x):
    y=np.exp(x-x.max(axis=1,keepdims=True));return y/y.sum(axis=1,keepdims=True)
def stats(y,p,pred=None):
    pred=p.argmax(axis=1) if pred is None else np.asarray(pred);conf=np.max(p,axis=1);correct=(pred==y)
    confusion=np.zeros((len(A),len(A)),int)
    for t,r in zip(y,pred):confusion[t,r]+=1
    f1=[2*confusion[k,k]/max(1,confusion[k,:].sum()+confusion[:,k].sum()) for k in range(len(A))]
    return {"accuracy":float(correct.mean()),"macro_f1":float(np.mean(f1)),"nll":float(-np.log(np.maximum(p[np.arange(len(y)),y],1e-12)).mean()),"brier":float(np.sum((p-np.eye(len(A))[y])**2,axis=1).mean()),"ece10":float(sum(np.sum(m)/len(y)*abs(correct[m].mean()-conf[m].mean()) for m in [(conf>=i/10)&(conf<((i+1)/10 if i<9 else 1.000001)) for i in range(10)] if m.any())),"cost_simulated":float(COST[y,pred].mean()),"confusion":confusion.tolist()}
def train(x,y,xv,yv,seed,epochs,kind,guard,log):
    rng=np.random.default_rng(seed);k=len(A);d=x.shape[1]
    if kind=="lineal":
        w=rng.normal(0,.02,(d,k));b=np.zeros(k)
        def logits(v):return v@w+b
        def weights():return {"W":w,"b":b}
    else:
        w=rng.normal(0,.18,(d,8));b=np.zeros(8);w2=rng.normal(0,.18,(8,k));b2=np.zeros(k)
        def logits(v):return np.tanh(v@w+b)@w2+b2
        def weights():return {"W":w,"b":b,"W2":w2,"b2":b2}
    ye=np.eye(k)[y];best=np.inf;best_ep=0;best_params=None
    for ep in range(1,epochs+1):
        guard();l=logits(x);p=sm(l);e=(p-ye)/len(x)
        if kind=="lineal":w-=.09*(x.T@e+.002*w);b-=.09*e.sum(axis=0)
        else:
            h=np.tanh(x@w+b);dw2=h.T@e+.002*w2;dh=(e@w2.T)*(1-h*h)
            w-=.09*(x.T@dh+.002*w);b-=.09*dh.sum(axis=0);w2-=.09*dw2;b2-=.09*e.sum(axis=0)
        pv=sm(logits(xv));loss=float(-np.log(np.maximum(pv[np.arange(len(yv)),yv],1e-12)).mean())
        if loss<best:best=loss;best_ep=ep;best_params={k:v.copy() for k,v in weights().items()}
        if ep==1 or ep%10==0 or ep==epochs:
            info=dict(seed=seed,kind=kind,epoch=ep,train_nll=float(-np.log(np.maximum(p[np.arange(len(y)),y],1e-12)).mean()),val_nll=loss,val_acc=float((pv.argmax(1)==yv).mean()),ram=ram())
            log.append(info);print(f"{kind:6} S{seed} EP {ep:03} train NLL={info['train_nll']:.4f} val NLL={loss:.4f} val acc={info['val_acc']:.3f} RAM={info['ram']:.3f} GiB",flush=True)
    return best_params,best_ep
def predict(x,p):return x@p["W"]+p["b"] if "W2" not in p else np.tanh(x@p["W"]+p["b"])@p["W2"]+p["b2"]
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--dataset",type=Path);parser.add_argument("--out",type=Path,default=ROOT/"runs");parser.add_argument("--epochs",type=int,default=100);parser.add_argument("--selftest",action="store_true");args=parser.parse_args()
    if not 1<=args.epochs<=300:parser.error("epochs 1..300")
    rows=[json.loads(l) for l in args.dataset.read_text(encoding="utf-8-sig").splitlines() if l.strip()] if args.dataset else demo();validate(rows)
    if args.selftest:
        c=rows[0];x,g,_=observable(c);assert len(x)==len(F);assert g["direct_ok"] and g["direct_value"]==c["expected_value"]
        _,g,_=observable(rows[1]);assert g["conflict"] and safe_route(0,g)==2 and not g["direct_ok"]
        _,g,_=observable(rows[6]);assert g["direct_ok"] and not g["conflict"]
        print("SELFTEST OK: grupos, FTS5, conflicto, retiro y guardia de respuesta; no entrenamiento");return
    out=args.out/("etapa6-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S"));out.mkdir(parents=True,exist_ok=False)
    (out/"casos.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")
    start=time.perf_counter();mr=ram();peak=psutil.Process().memory_info().rss
    status={"status":"partial","started":now(),"scope":"synthetic structured proxy; labels authored by scenario; neither live language nor external fact verification" if not args.dataset else "user supplied labelled cases","dataset_sha256":digest(out/"casos.jsonl"),"script_sha256":digest(Path(__file__)),"seed":[21,42,73],"features":list(F),"actions":list(A),"epochs":args.epochs,"cost_matrix":COST.tolist(),"model_language_calls":0}
    def guard():
        nonlocal mr,peak
        r=ram();mr=min(mr,r);peak=max(peak,psutil.Process().memory_info().rss)
        if r<.75:raise RuntimeError("Guardián: RAM disponible < .75 GiB")
        if time.perf_counter()-start>120:raise RuntimeError("Límite 120 s")
    log=[]
    try:
        obs=[]
        for r in rows:guard();obs.append(observable(r))
        X=np.array([t[0] for t in obs]);Y=np.array([A.index(r["expected_action"]) for r in rows]);splits={s:np.array([r["split"]==s for r in rows]) for s in ("train","val","test")};tr,va,te=(splits[s] for s in ("train","val","test"))
        mu=X[tr].mean(0);sigma=X[tr].std(0);sigma=np.where(sigma<1e-8,1,sigma);Z=(X-mu)/sigma
        status["split_counts"]={s:int(m.sum()) for s,m in splits.items()}
        actual=np.where(te)[0];yy=Y[te];rulepred=np.array([rule(obs[i][0],obs[i][1]) for i in actual]);models=[];status["models"]=models
        # Baseline probabilities are one-hot rules, NOT measured calibrated probabilities.
        status["rule"]={"accuracy":float((rulepred==yy).mean()),"cost_simulated":float(COST[yy,rulepred].mean()),"wrong_direct":int(((rulepred==0)&(yy!=0)).sum())}
        direct_good=int(((rulepred==0)&(yy==0)).sum());status["rule"]["correct_direct_count"]=direct_good
        status["rule"]["decisions"]=[dict(id=rows[i]["id"],expected=A[Y[i]],predicted=A[int(v)],candidates=obs[i][2]) for i,v in zip(actual,rulepred)]
        for kind in ("lineal","mlp"):
            for seed in (21,42,73):
                p,best_ep=train(Z[tr],Y[tr],Z[va],Y[va],seed,args.epochs,kind,guard,log)
                # Calibration temperature selected only on validation.
                lv=predict(Z[va],p);temps=[.5,.75,1.,1.25,1.5,2.,3.]
                temp=min(temps,key=lambda t:float(-np.log(np.maximum(sm(lv/t)[np.arange(sum(va)),Y[va]],1e-12)).mean()))
                pv=sm(lv/temp);yval=Y[va];vp=pv.argmax(1);val_g=[obs[i][1] for i in np.where(va)[0]]
                # Threshold chosen on validation, full coverage favored under ties.
                threshold=min([0.,.4,.5,.6,.7,.8,.9],key=lambda th:(float(COST[yval,np.array([safe_route(v if c>=th else 4,g) for v,c,g in zip(vp,pv.max(1),val_g)])].mean()),th))
                probs=sm(predict(Z[te],p)/temp);raw=probs.argmax(1);res=np.array([safe_route(v if c>=threshold else 4,obs[i][1]) for i,v,c in zip(actual,raw,probs.max(1))])
                checkpoint=out/f"{kind}-s{seed}.npz";np.savez_compressed(checkpoint,**p,mean=mu,scale=sigma,temperature=np.array(temp),threshold=np.array(threshold),features=np.array(F),actions=np.array(A))
                models.append({"kind":kind,"seed":seed,"parameters":int(sum(v.size for v in p.values())),"best_epoch":best_ep,"temperature":temp,"threshold":threshold,"raw":stats(yy,probs),"guarded_accuracy":float((res==yy).mean()),"guarded_cost_simulated":float(COST[yy,res].mean()),"wrong_direct":int(((res==0)&(yy!=0)).sum()),"correct_direct_count":int(((res==0)&(yy==0)).sum()),"checkpoint_bytes":checkpoint.stat().st_size,"checkpoint_sha256":digest(checkpoint),"decisions":[{"id":rows[i]["id"],"expected":A[Y[i]],"predicted":A[int(v)],"guarded":A[int(r)],"probabilities":dict(zip(A,map(float,pp))),"candidates":obs[i][2]} for i,v,r,pp in zip(actual,raw,res,probs)]})
        status["models"]=models;status["status"]="complete"
    except BaseException as e:status["error"]=str(e);raise
    finally:
        status.update(wall_s=time.perf_counter()-start,ram_available_sampled_min_gib=mr,python_rss_sampled_max_mib=peak/2**20)
        write(out/"resumen.json",status)
        if log:
            with (out/"epocas.csv").open("w",newline="",encoding="utf-8") as f:w=csv.DictWriter(f,fieldnames=list(log[0]));w.writeheader();w.writerows(log)
        lines=["# E06 · Saber cuándo callar",status["scope"],f"Estado: {status['status']}; sin SLM. RAM mínima {mr:.3f} GiB.","","| Modelo | Acierto raw | Acierto guardado | Coste sintético | Directas correctas | Directas erróneas |","|---|---:|---:|---:|---:|---:|"]
        if "rule" in status:
            r=status["rule"];lines.append(f"| Reglas | - | {r['accuracy']:.3f} | {r['cost_simulated']:.3f} | {r['correct_direct_count']} | {r['wrong_direct']} |")
        for m in status.get("models",[]):lines.append(f"| {m['kind']} s{m['seed']} | {m['raw']['accuracy']:.3f} | {m['guarded_accuracy']:.3f} | {m['guarded_cost_simulated']:.3f} | {m['correct_direct_count']} | {m['wrong_direct']} |")
        lines+=["","Etiquetas de ruta predefinidas por escenarios; no demuestra que la voz responda ni que se verifique el mundo real. El guardián de evidencia bloquea respuesta directa sin ID y dato activo, confirmado y sin conflicto. La confianza se calibra y el umbral se decide en validación; test no selecciona parámetros."]
        for m in status.get("models",[]):
            lines+=["",f"## {m['kind']} / semilla {m['seed']} (T={m['temperature']}, umbral={m['threshold']})"]
            for d in m["decisions"]:lines.append(f"- {d['id']}: esperado {d['expected']}; crudo {d['predicted']}; guardado {d['guarded']}; "+", ".join(f"{k} {v:.3f}" for k,v in d["probabilities"].items()))
        (out/"LECTURA.md").write_text("\n".join(lines),encoding="utf-8")
        print("REGISTRO",out,status["status"],flush=True)
if __name__=="__main__":main()
