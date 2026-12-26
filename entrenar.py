"""Hija v0 / trainable two-layer multi-label association network, offline."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,csv,datetime,hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
import psutil
P=Path(__file__).resolve().parent
FLOOR_GIB=0.75
def now():return datetime.datetime.now().astimezone().isoformat()
def mem():return psutil.virtual_memory().available/2**30
def sig(x):return 1/(1+np.exp(-np.clip(x,-40,40)))
def load():
    mf=json.loads((P/'dataset_manifest.json').read_text(encoding='utf-8'))
    b=(P/'dataset.jsonl').read_bytes()
    assert hashlib.sha256(b).hexdigest()==mf['dataset_sha256'],'Dataset changed'
    rows=[json.loads(l) for l in b.decode('utf-8').splitlines() if l]
    themes=mf['themes']; n=len(themes)
    assert len(set(r['id'] for r in rows))==len(rows)
    assert all(len({r['split'] for r in rows if r['group']==g})==1 for g in set(r['group'] for r in rows))
    assert all(set(r['input']+r['previous']+r['target'])<=set(themes) for r in rows)
    def vec(vals):return [float(k in vals) for k in themes]
    X=np.array([vec(r['input'])+vec(r['previous'])+[float(r['lineage']=='sub_velum')] for r in rows],dtype=np.float32)
    Y=np.array([vec(r['target']) for r in rows],dtype=np.float32)
    return mf,rows,themes,X,Y
def init(rng,d,h,k):
    return [rng.normal(0,math.sqrt(2/(d+h)),(d,h)).astype(np.float32),np.zeros(h,np.float32),
        rng.normal(0,math.sqrt(2/(h+k)),(h,k)).astype(np.float32),np.zeros(k,np.float32)]
def forward(X,w):
    h=np.tanh(X@w[0]+w[1]); z=h@w[2]+w[3]; return h,z,sig(z)
def loss_fn(z,y):return float(np.mean(np.logaddexp(0,z)-y*z))
def metrics(p,y):
    p=np.clip(p,1e-6,1-1e-6); pred=p>=.5; actual=y>0
    tp=np.sum(pred&actual);fp=np.sum(pred&~actual);fn=np.sum(~pred&actual)
    top=np.argsort(-p,axis=1)[:,:3]
    micro=float(2*tp/max(1,2*tp+fp+fn))
    recall3=float(np.mean(np.sum(np.take_along_axis(actual,top,axis=1),axis=1)/np.maximum(1,np.sum(actual,axis=1))))
    return {'bce':float(np.mean(-y*np.log(p)-(1-y)*np.log(1-p))),'micro_f1':micro,'recall_at_3':recall3}
def grad(X,Y,w,l2=.001):
    h,z,p=forward(X,w);dz=(p-Y)/Y.size
    dw2=h.T@dz+l2*w[2]; db2=dz.sum(axis=0)
    dh=(dz@w[2].T)*(1-h*h)
    return [X.T@dh+l2*w[0],dh.sum(axis=0),dw2,db2]
def selftest():
    mf,rows,th,X,Y=load()
    assert X.shape==(len(rows),2*len(th)+1)
    rng=np.random.default_rng(42); w=init(rng,4,5,3)
    x=rng.normal(size=(12,4)).astype(np.float32); y=(rng.random((12,3))>.5).astype(np.float32)
    initial=loss_fn(forward(x,w)[1],y)
    for _ in range(100):
        g=grad(x,y,w,0)
        for i in range(4): w[i]-=.15*g[i]
    final=loss_fn(forward(x,w)[1],y)
    assert final<initial,(initial,final)
    assert np.isfinite(final)
    print(f'SELFTEST OK: filas={len(rows)}, dimensión={X.shape[1]}, pérdida sintética {initial:.4f}->{final:.4f}',flush=True)
def write_json(path,obj):
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');os.replace(tmp,path)
def pilot(args):
    mf,rows,themes,X,Y=load(); k=len(themes)
    if mem()<FLOOR_GIB:raise RuntimeError('RAM libre insuficiente para iniciar')
    try: psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except (AttributeError,psutil.Error): pass
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out=P/'runs'/f'piloto-{stamp}'; out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic(); deadline=start+args.max_minutes*60
    split={s:np.array([r['split']==s for r in rows]) for s in ('train','val','test')}
    assert all(v.sum()>0 for v in split.values())
    journal=out/'eventos.jsonl'; csvfile=out/'epocas.csv'; statuspath=out/'estado.json'
    stopfile=out/'STOP'; state={'status':'running','started':now(),'pid':os.getpid(),'context':'chatgpt-dot: arquitectura local numpy; modelo LLM congelado/no cargado','dataset_sha256':mf['dataset_sha256'],'resource_floor_gib':FLOOR_GIB,'max_minutes':args.max_minutes,'trials':[]}
    min_ram=mem()
    def log(kind,**kv):
        e={'time':now(),'kind':kind,**kv}
        with journal.open('a',encoding='utf-8') as f:f.write(json.dumps(e,ensure_ascii=False)+'\n')
    def status(**kv):
        state.update(kv);write_json(statuspath,state)
    def halt():
        nonlocal min_ram
        free=mem();min_ram=min(min_ram,free)
        if stopfile.exists():return 'stop_requested'
        if free<FLOOR_GIB:return 'ram_guard'
        if time.monotonic()>=deadline:return 'time_cap'
        return None
    train,val,test=(split[x] for x in ('train','val','test'))
    print('\n=== HIJA v0 | ENTRENAMIENTO REAL | CPU LOCAL ===',flush=True)
    print(f'Dataset: {len(rows)} pares | train={train.sum()} val={val.sum()} test={test.sum()} | temas={k} | 49 entradas -> 16 ocultas -> 24 salidas',flush=True)
    print(f'Ruta de registros: {out}\nCtrl+C o archivo STOP para detener. Límite: {args.max_minutes} min; parada temprana por validación.',flush=True)
    log('start',parameters={'hidden':16,'epochs_max':args.epochs,'seeds':args.seeds,'lr':.015,'patience':35,'min_delta':.0005,'thread_limit':1},counts=mf['counts'])
    status()
    reason=None
    trials=[]
    # Baselines fitted on train only; test results withheld until all fitted.
    base_freq=Y[train].mean(axis=0)
    fitted=[]
    try:
      with csvfile.open('w',newline='',encoding='utf-8') as cf:
        writer=csv.DictWriter(cf,fieldnames=['run','seed','variant','epoch','train_bce','val_bce','val_f1','val_recall3','ram_free_gib','elapsed_s'])
        writer.writeheader();cf.flush()
        for seed in args.seeds:
          for variant in ('sin_memoria','con_memoria'):
            reason=halt()
            if reason:break
            x=X.copy()
            if variant=='sin_memoria':x[:,k:2*k]=0
            rng=np.random.default_rng(seed);w=init(rng,x.shape[1],16,k)
            m=[np.zeros_like(a) for a in w];v=[np.zeros_like(a) for a in w]
            best=None;best_loss=float('inf');best_epoch=0;no_improve=0
            tag=f'{variant}-s{seed}'; print(f'\n=== {tag} | inicio entrenamiento ===',flush=True)
            for epoch in range(1,args.epochs+1):
                reason=halt()
                if reason:break
                g=grad(x[train],Y[train],w)
                for i in range(4):
                    m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i]
                    w[i]-=.015*(m[i]/(1-.9**epoch))/(np.sqrt(v[i]/(1-.999**epoch))+1e-7)
                tr=loss_fn(forward(x[train],w)[1],Y[train])
                vm=metrics(forward(x[val],w)[2],Y[val])
                if not np.isfinite(tr+vm['bce']):raise RuntimeError('Pérdida no finita')
                if vm['bce']<best_loss-.0005:
                    best_loss=vm['bce'];best=[a.copy() for a in w];best_epoch=epoch;no_improve=0
                else:no_improve+=1
                row={'run':tag,'seed':seed,'variant':variant,'epoch':epoch,'train_bce':round(tr,6),'val_bce':round(vm['bce'],6),'val_f1':round(vm['micro_f1'],5),'val_recall3':round(vm['recall_at_3'],5),'ram_free_gib':round(mem(),3),'elapsed_s':round(time.monotonic()-start,2)}
                writer.writerow(row);cf.flush()
                if epoch==1 or epoch%5==0 or no_improve>=35:
                    print(f'{tag} | ep {epoch:03d} | train {tr:.4f} | val {vm["bce"]:.4f} | F1 {vm["micro_f1"]:.3f} | RAM libre {row["ram_free_gib"]:.2f} GiB',flush=True)
                    log('epoch',**row);status(current=row,best_epoch=best_epoch,min_ram_gib=round(min_ram,3))
                if no_improve>=35:break
                # Throttle a tiny model to keep the UI responsive, never busy-wait.
                time.sleep(args.pause)
            if best is not None:
                np.savez_compressed(out/f'{tag}.npz',W1=best[0],b1=best[1],W2=best[2],b2=best[3],themes=np.array(themes))
                trl={'variant':variant,'seed':seed,'epochs':epoch,'best_epoch':best_epoch,'val':metrics(forward(x[val],best)[2],Y[val]),'stopped':reason or ('early_stop' if no_improve>=35 else 'epoch_cap')}
                fitted.append((trl,x,best));trials.append(trl)
                status(trials=trials,current=None)
                log('checkpoint',**trl)
                print(f'CHECKPOINT {tag} | best epoch {best_epoch} | {trl["stopped"]}',flush=True)
            if reason:break
          if reason:break
    except KeyboardInterrupt:reason='keyboard_interrupt'
    except Exception as e:reason='error';state['error']=repr(e);log('error',error=repr(e))
    finally:
        # Held-out test used here, AFTER learning and model selection. No data writes to originals.
        for trl,x,w in fitted:
            pr=forward(x[test],w)[2]
            trl['test']=metrics(pr,Y[test])
            for lineage in ('psycho_bot','sub_velum'):
                mask=np.array([r['lineage']==lineage for r in rows])&test
                if mask.any():trl['test_'+lineage]=metrics(forward(x[mask],w)[2],Y[mask])
        baselines={'frequency':metrics(np.tile(base_freq,(test.sum(),1)),Y[test]),
            'prompt_copy':metrics(np.clip(X[test,:k]*.8+.1,.01,.99),Y[test])}
        # Read-only probe: effect of one theme on output probabilities, not a causal truth graph.
        for trl,x,w in fitted:
            if trl['variant']=='con_memoria':
                z=np.zeros((k+1,x.shape[1]),dtype=np.float32);z[1:,:k]=np.eye(k)
                p=forward(z,w)[2];delta=p[1:]-p[0]
                edges=[]
                for i,t in enumerate(themes):
                    for j in np.argsort(-delta[i])[:3]:
                        edges.append({'from':t,'to':themes[j],'delta_probability':float(delta[i,j])})
                write_json(out/f'asociaciones-s{trl["seed"]}.json',edges)
        state.update(status='finished' if not reason else 'stopped',finished=now(),reason=reason or 'trials_complete',
            elapsed_s=round(time.monotonic()-start,2),min_ram_gib=round(min_ram,3),final_ram_gib=round(mem(),3),trials=trials,baselines=baselines)
        write_json(statuspath,state);write_json(out/'resultado.json',state)
        log('finish',reason=state['reason'],elapsed_s=state['elapsed_s'],trial_count=len(trials))
        print('\n=== FIN ===',flush=True)
        for t in trials:
            print(f'{t["variant"]} seed {t["seed"]}: val BCE {t["val"]["bce"]:.3f}, test F1 {t["test"]["micro_f1"]:.3f}, recall@3 {t["test"]["recall_at_3"]:.3f}',flush=True)
        print('Resultado:',out/'resultado.json',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true');p.add_argument('--max-minutes',type=float,default=120);p.add_argument('--epochs',type=int,default=250);p.add_argument('--seeds',type=int,nargs='+',default=[21,42,73]);p.add_argument('--pause',type=float,default=.2)
    a=p.parse_args()
    if a.selftest:selftest()
    else:
        assert 0<a.max_minutes<=120 and 1<=a.epochs<=500 and .1<=a.pause<=2
        pilot(a)
