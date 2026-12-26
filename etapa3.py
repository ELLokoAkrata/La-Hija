"""ETAPA III · El peso del recuerdo.
Bandido contextual, entorno sintético. No LLM ni cambio de la MLP.
"""
import argparse, datetime, hashlib, json, random, time, math, statistics
import psutil
from collections import defaultdict, Counter
from pathlib import Path
P=Path(__file__).resolve().parent
SEEDS=(21,42,73)
ACTIONS=("CONFIAR","IGNORAR","VERIFICAR")
RELIABILITY={"normal":(.90,.62,.28),"cambio":(.28,.62,.90)}
CUE=.72; VERIFY=.96; COST=(.15,.80)
TRAIN=6000; ADAPT=3000; TEST=1500
FLOOR=.75; LIMIT=90
START=time.monotonic()
MIN_RAM=99.

def now():return datetime.datetime.now().astimezone().isoformat()
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(65536),b""):h.update(b)
    return h.hexdigest()
PILOT=None
def parents():
    if PILOT is None:return {}
    base=PILOT
    return {x.name:digest(x) for x in [P/"dataset.jsonl",*sorted(base.glob("*.npz"))]}
def mem():return psutil.virtual_memory().available/2**30
def guard():
    global MIN_RAM
    ram=mem();MIN_RAM=min(MIN_RAM,ram)
    if ram<FLOOR:raise RuntimeError(f"RAM libre {ram:.3f} GiB < {FLOOR}")
    if time.monotonic()-START>LIMIT:raise RuntimeError("límite temporal 90s")
def save(p,x):
    q=p.with_suffix(p.suffix+".tmp");q.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding="utf-8");q.replace(p)
def pm(regime,source,age):
    r=RELIABILITY[regime][source]
    return r if age==0 else .5+.55*(r-.5)
def make(rng,regime):
    y=rng.randrange(2);source=rng.randrange(3);age=rng.randrange(2);cost=rng.randrange(2)
    draw=lambda p:y if rng.random()<p else 1-y
    m=draw(pm(regime,source,age));cue=draw(CUE);verification=draw(VERIFY)
    return ((source,age,int(m==cue),cost),m,cue,verification,y)
def perform(c,a):
    state,m,cue,v,y=c
    guess=(m,cue,v)[a];correct=int(guess==y);cost=COST[state[3]] if a==2 else 0.
    return correct, (1. if correct else -1.)-cost,cost
def theoretical(state,regime):
    s,age,agree,ci=state;p=pm(regime,s,age)
    p_m=(p*CUE/(p*CUE+(1-p)*(1-CUE))) if agree else (p*(1-CUE)/(p*(1-CUE)+(1-p)*CUE))
    p_c=p_m if agree else 1-p_m
    return (2*p_m-1,2*p_c-1,2*VERIFY-1-COST[ci])
def best(values):return max(range(3),key=lambda a:values[a])
def fixed(c):
    _,_,agree,ci=c[0]
    return 0 if agree else 2 if ci==0 else 1
def metric(cases,policy,write,seed,phase,name):
    n=0;r=0.;correct=0;cost=0.;actions=Counter();by=defaultdict(lambda:[0,0.,0,0])
    for i,c in enumerate(cases):
        if i%250==0:guard()
        a=policy(c);hit,reward,spent=perform(c,a);n+=1;r+=reward;correct+=hit;cost+=spent
        actions[ACTIONS[a]]+=1
        s=c[0];g=by[str(s[0])];g[0]+=1;g[1]+=reward;g[2]+=hit;g[3]+=int(a==2)
        write({"phase":phase,"seed":seed,"policy":name,"i":i,"context":list(s),"memory":c[1],"cue":c[2],
               "action":ACTIONS[a],"verification_observed":c[3] if a==2 else None,"truth_audit":c[4],"correct":hit,"reward":reward,"cost":spent})
    return {"n":n,"reward_mean":r/n,"accuracy":correct/n,"verification_rate":actions["VERIFICAR"]/n,"cost_mean":cost/n,
            "actions":dict(actions),"by_source":{k:{"n":v[0],"reward_mean":v[1]/v[0],"accuracy":v[2]/v[0],"verification_rate":v[3]/v[0]} for k,v in by.items()}}
def train(rng,policy_rng,regime,steps,q,counts,tag,seed,write,adapt=False):
    blocks=[];total=0.;hits=0;verify=0
    for i in range(steps):
        if i%250==0:guard()
        c=make(rng,regime);s=c[0]
        eps=.18-(.13*i/max(1,steps-1)) if not adapt else .15
        # No hidden target or verification result before choosing action.
        a=policy_rng.randrange(3) if policy_rng.random()<eps else best(q[s])
        hit,r,cost=perform(c,a);counts[s][a]+=1
        alpha=.08 if adapt else 1./counts[s][a]
        q[s][a]+=alpha*(r-q[s][a])
        total+=r;hits+=hit;verify+=int(a==2)
        write({"phase":tag,"seed":seed,"i":i,"context":list(s),"memory":c[1],"cue":c[2],"action":ACTIONS[a],
               "verification_observed":c[3] if a==2 else None,"truth_audit":c[4],"correct":hit,"reward":r,"cost":cost,"q_after":q[s][a]})
        if (i+1)%1000==0 or i+1==steps:
            n=1000 if (i+1)%1000==0 else (i+1)%1000
            b={"block":len(blocks)+1,"n":n,"reward_mean":total/n,"accuracy":hits/n,"verification_rate":verify/n}
            blocks.append(b)
            print(f"{tag:12s} seed={seed} bloque={b['block']:02d} n={n} recompensa={b['reward_mean']:.3f} acierto={b['accuracy']:.3f} verifica={b['verification_rate']:.3f} RAM={MIN_RAM:.2f}GiB",flush=True)
            total=0.;hits=verify=0
    return blocks
def selftest():
    c=((0,0,0,0),1,0,1,1)
    assert perform(c,0)==(1,1.,0.) and perform(c,1)==(0,-1.,0.) and perform(c,2)==(1,.85,.15)
    assert best(theoretical((0,0,0,1),"normal"))==0
    assert best(theoretical((2,0,0,1),"normal"))==1
    assert best(theoretical((0,0,0,1),"cambio"))==1
    assert best(theoretical((1,0,0,0),"normal"))==2
    x=make(random.Random(21),"normal");assert x==make(random.Random(21),"normal")
    print("AUTOPRUEBA: 6 condiciones OK")
def main():
    p=argparse.ArgumentParser();p.add_argument("--selftest",action="store_true")
    p.add_argument("--pilot",type=Path,help="Opcional: run etapa I; comprueba que no cambien dataset/pesos")
    a=p.parse_args()
    global PILOT
    PILOT=a.pilot.resolve() if a.pilot else None
    if PILOT is not None and not (PILOT.is_dir() and all((PILOT/f'con_memoria-s{k}.npz').is_file() for k in SEEDS)):p.error('Run piloto incompleto')
    if a.selftest:selftest();return
    guard()
    out=P/"runs"/("etapa3-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    out.mkdir(exist_ok=False)
    before=parents();status={"status":"running","started":now(),"stage":"Etapa III · El peso del recuerdo",
       "nature":"simulacion sintetica independiente de corpus y MLP","seeds":SEEDS,"train_per_seed":TRAIN,"adapt_per_seed":ADAPT,"test_per_seed":TEST,
       "floor_gib":FLOOR,"limit_seconds":LIMIT,"model":"tabla Q contextual 24 estados x 3 acciones = 72 estimaciones",
       "reliability":RELIABILITY,"age_factor":.55,"cue":CUE,"verification":VERIFY,"costs":COST,"checkpoint_sha_before":before}
    save(out/"estado.json",status)
    summary={}; qs={};blocks={}
    try:
        with (out/"decisiones.jsonl").open("w",encoding="utf-8") as f:
            def write(x):f.write(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n")
            for seed in SEEDS:
                guard();q=defaultdict(lambda:[0.,0.,0.]);counts=defaultdict(lambda:[0,0,0])
                blocks[str(seed)]={"normal":train(random.Random(seed),random.Random(seed+10000),"normal",TRAIN,q,counts,"entrena",seed,write)}
                frozen={k:list(v) for k,v in q.items()}
                normal_rng=random.Random(seed+20000);shift_rng=random.Random(seed+30000)
                normal=[make(normal_rng,"normal") for _ in range(TEST)]
                shifted=[make(shift_rng,"cambio") for _ in range(TEST)]
                # Fixed test sets never train; evaluation chooses action using c[0] only.
                policies={"aprendida":lambda c:best(frozen.get(c[0],[0,0,0])),"confiar":lambda c:0,"ignorar":lambda c:1,"verificar":lambda c:2,"regla_fija":fixed}
                d={}
                for tag,cases,regime in [("normal",normal,"normal"),("cambio",shifted,"cambio")]:
                    d[tag]={k:metric(cases,v,write,seed,tag,k) for k,v in policies.items()}
                    d[tag]["oraculo_contextual"]=metric(cases,lambda c:best(theoretical(c[0],regime)),write,seed,tag,"oraculo_contextual")
                blocks[str(seed)]["adaptacion"]=train(random.Random(seed+40000),random.Random(seed+50000),"cambio",ADAPT,q,counts,"reentrada",seed,write,True)
                d["cambio"]["readaptada"]=metric(shifted,lambda c:best(q.get(c[0],[0,0,0])),write,seed,"cambio","readaptada")
                qs[str(seed)]={"frozen":{str(k):v for k,v in frozen.items()},"adapted":{str(k):v for k,v in q.items()}}
                summary[str(seed)]=d
                print(f"seed={seed} eval normal r={d['normal']['aprendida']['reward_mean']:.3f}, cambio congelado={d['cambio']['aprendida']['reward_mean']:.3f}, readaptada={d['cambio']['readaptada']['reward_mean']:.3f}",flush=True)
        agg={}
        for phase in ("normal","cambio"):
            names=summary[str(SEEDS[0])][phase].keys()
            agg[phase]={n:{m:statistics.mean(summary[str(k)][phase][n][m] for k in SEEDS) for m in ("reward_mean","accuracy","verification_rate","cost_mean")} for n in names}
        after=parents()
        if before!=after:raise RuntimeError("dataset/checkpoint cambiado")
        status.update(status="complete",finished=now(),seconds=round(time.monotonic()-START,3),min_ram_gib=round(MIN_RAM,3),parents_unchanged=True if PILOT else None,aggregate=agg,per_seed=summary)
        save(out/"politicas.json",qs);save(out/"bloques.json",blocks);save(out/"resumen.json",status);save(out/"estado.json",status)
        print("FIN",out.name,flush=True)
    except BaseException as exc:
        status.update(status="partial",reason=str(exc),finished=now(),min_ram_gib=MIN_RAM)
        save(out/"estado.json",status)
        raise
if __name__=="__main__":main()
