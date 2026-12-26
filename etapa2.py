"""Hija etapa 2. Fixed-checkpoint ablation + separate synthetic decision world."""
import argparse, csv, hashlib, json, time
from pathlib import Path
from collections import defaultdict
from entrenar import P, load, forward, metrics, np, mem, now

PILOT=None
SEEDS=(21,42,73)
MODES=('real','vacia','permutada')
FLOOR=.75
START=time.monotonic()

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def guard():
    if mem()<FLOOR: raise RuntimeError('RAM libre inferior a 0.75 GiB')
    if time.monotonic()-START>90: raise RuntimeError('Limite de 90 segundos')
def save(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')

def ablation(out):
    _,rows,themes,X,Y=load(); n=len(themes)
    idx=np.array([i for i,r in enumerate(rows) if r['split']=='val'])
    x,y=X[idx].copy(),Y[idx]; active=np.any(x[:,n:2*n]!=0,axis=1)
    records=[]; cases=[]; probes=[]; before={p.name:sha(p) for p in PILOT.glob('*.npz')}
    for seed in SEEDS:
        guard()
        p=PILOT/f'con_memoria-s{seed}.npz'
        with np.load(p,allow_pickle=False) as ck:
            assert ck['themes'].tolist()==themes
            w=[ck[k] for k in ('W1','b1','W2','b2')]
        pred=forward(x,w)[2]
        empty=x.copy(); empty[:,n:2*n]=0
        options=[('real',x),('vacia',empty)]
        # Shuffle previous-label vectors among rows of OTHER validation groups.
        # 30 repeated draws; actual labels and current input never change.
        rg=np.random.default_rng(seed+1000)
        groups=[rows[i]['group'] for i in idx]
        for k in range(30):
            xp=x.copy()
            for j,g in enumerate(groups):
                if active[j]:
                    choices=[l for l,h in enumerate(groups) if h!=g and active[l]]
                    if choices: xp[j,n:2*n]=x[int(rg.choice(choices)),n:2*n]
            options.append(('permutada',xp))
        for mode,xp in options:
            guard(); pp=forward(xp,w)[2]
            for label,mask in [('todas',np.ones(len(idx),bool)),('con_historial',active)]:
                if mask.any(): records.append(dict(seed=seed,mode=mode,subset=label,**metrics(pp[mask],y[mask]),delta_abs=float(np.abs(pp[mask]-pred[mask]).mean())))
        # Same current input, explicit counterfactual previous contexts; not scores of truth.
        for previous in ([],['codigo','evidencia'],['afecto','identidad'],['caos','contradiccion']):
            probe=np.zeros((1,2*n+1),dtype=np.float32)
            probe[0,themes.index('colectivo')]=1
            for t in previous: probe[0,n+themes.index(t)]=1
            pp=forward(probe,w)[2][0]
            probes.append(dict(seed=seed,input=['colectivo'],previous=previous,predictions={t:float(v) for t,v in zip(themes,pp)}))
        for j,i in enumerate(idx):
            pp=forward(empty,w)[2][j]
            cases.append(dict(seed=seed,id=rows[i]['id'],input=rows[i]['input'],previous=rows[i]['previous'],target=rows[i]['target'],real={t:float(v) for t,v in zip(themes,pred[j])},vacia={t:float(v) for t,v in zip(themes,pp)}))
    means={}
    for subset in ('todas','con_historial'):
        means[subset]={}
        for mode in MODES:
            a=[r for r in records if r['subset']==subset and r['mode']==mode]
            if a: means[subset][mode]={k:float(np.mean([r[k] for r in a])) for k in ('bce','micro_f1','recall_at_3','delta_abs')}
    assert before=={p.name:sha(p) for p in PILOT.glob('*.npz')}
    result=dict(n_val=len(idx),n_prev_nonempty=int(active.sum()),means=means,checkpoints=before,records=records,probes=probes,cases=cases)
    save(out/'memoria.json',result)
    print('VALIDACION',len(idx),'filas; historial no vacio:',int(active.sum()),flush=True)
    for subset,m in means.items():
        for mode,v in m.items(): print(f'{subset:15} {mode:10} BCE {v["bce"]:.4f} F1 {v["micro_f1"]:.4f} R@3 {v["recall_at_3"]:.4f} delta_abs {v["delta_abs"]:.4f}',flush=True)
    return result

def trajectory(rng,steps):
    hidden=int(rng.integers(2)); states=[]
    for _ in range(steps):
        states.append(hidden)
        if rng.random()<.15: hidden=1-hidden
    return states

def obs(mode,receipt,rng):
    if receipt==2 or mode=='vacia': return 2
    if mode=='permutada': return int(rng.integers(2))
    return receipt

def choose(q,s,rng,eps):
    if rng.random()<eps: return int(rng.integers(2))
    best=np.flatnonzero(q[s]==q[s].max()); return int(rng.choice(best))

def world(out):
    # Hidden channel persists with p=.85. Action A/B yields observable reward +1/-1.
    # Receipt inferred from action and reward, NOT leaked next hidden channel.
    # Same worlds across modes; disjoint train/eval RNG streams. Policy trained by Q-learning.
    E=200; T=10; TEST=100; results=[]; windows=[]
    with (out/'decisiones.jsonl').open('w',encoding='utf-8') as log:
        for seed in SEEDS:
            train_rng=np.random.default_rng(seed+2000); eval_rng=np.random.default_rng(seed+9000)
            train=[trajectory(train_rng,T) for _ in range(E)]
            evaluation=[trajectory(eval_rng,T) for _ in range(TEST)]
            for mode in MODES:
                guard(); q=np.zeros((3,2)); q0=q.copy(); rng=np.random.default_rng(seed+4000); noise=np.random.default_rng(seed+6000)
                returns=[]; acc=[]
                for ep,states in enumerate(train):
                    if ep%20==0: guard()
                    s=2; total=0; hits=0; eps=max(.05,.35*(1-ep/E))
                    for t,h in enumerate(states):
                        a=choose(q,s,rng,eps); reward=1 if a==h else -1
                        receipt=a if reward==1 else 1-a
                        next_s=obs(mode,receipt,noise); old=float(q[s,a]); target=reward+(0.8*float(q[next_s].max()) if t<T-1 else 0)
                        q[s,a]+=.15*(target-old); total+=reward; hits+=int(reward==1)
                        log.write(json.dumps(dict(phase='train',seed=seed,mode=mode,ep=ep,t=t,observation=s,action=a,reward=reward,hidden_for_audit=h,receipt=receipt,next_observation=next_s,q_before=old,q_after=float(q[s,a])))+'\n')
                        s=next_s
                    returns.append(total);acc.append(hits/T)
                    if (ep+1)%50==0:
                        win=dict(seed=seed,mode=mode,through_episode=ep+1,mean_reward=float(np.mean(returns[-50:])),success=float(np.mean(acc[-50:])))
                        windows.append(win);print(f'{mode:10} semilla {seed} episodios {ep+1:3} | recompensa {win["mean_reward"]:+.2f} /10 | acierto {win["success"]:.1%}',flush=True)
                # frozen evaluation, no policy updates
                qfinal=q.copy(); hits=0; reward_sum=0; post_initial_hits=0
                eval_dec=np.random.default_rng(seed+12000); eval_noise=np.random.default_rng(seed+13000)
                for ep,states in enumerate(evaluation):
                    s=2
                    for t,h in enumerate(states):
                        a=choose(q,s,eval_dec,0); reward=1 if a==h else -1
                        receipt=a if reward==1 else 1-a; next_s=obs(mode,receipt,eval_noise)
                        hits+=int(reward==1); post_initial_hits+=int(reward==1 and t>0);reward_sum+=reward
                        log.write(json.dumps(dict(phase='eval',seed=seed,mode=mode,ep=ep,t=t,observation=s,action=a,reward=reward,hidden_for_audit=h,receipt=receipt,next_observation=next_s))+'\n');s=next_s
                assert np.array_equal(q,qfinal) and not np.array_equal(q,q0)
                results.append(dict(seed=seed,mode=mode,test_accuracy=hits/(TEST*T),post_initial_accuracy=post_initial_hits/(TEST*(T-1)),mean_episode_reward=reward_sum/TEST,q=q.tolist(),train_first50=float(np.mean(acc[:50])),train_last50=float(np.mean(acc[-50:]))))
    summary={m:{k:float(np.mean([r[k] for r in results if r['mode']==m])) for k in ('test_accuracy','post_initial_accuracy','mean_episode_reward','train_first50','train_last50')} for m in MODES}
    for mode,v in summary.items(): print(f'TEST {mode:10} acierto {v["test_accuracy"]:.1%} | recompensa {v["mean_episode_reward"]:+.2f}/10',flush=True)
    save(out/'mundo.json',dict(protocol=dict(train=E,eval=TEST,steps=T,seeds=SEEDS,flip=.15,alpha=.15,gamma=.8,initial='unknown',readout='reward receipt'),results=results,means=summary,windows=windows))
    return summary

def main():
    global PILOT
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',required=True,help='Ruta al run completo de etapa I');args=parser.parse_args()
    PILOT=Path(args.pilot).resolve()
    if not PILOT.is_dir() or not all((PILOT/f'con_memoria-s{k}.npz').is_file() for k in SEEDS):parser.error('Se requieren los tres checkpoints con memoria')
    guard();out=P/'runs'/('etapa2-'+time.strftime('%Y%m%d-%H%M%S'));out.mkdir()
    print('ETAPA 2 ->',out.name,flush=True)
    a=ablation(out); w=world(out);save(out/'resumen.json',dict(status='complete',date=now(),seconds=time.monotonic()-START,validation=a['means'],validation_n=a['n_val'],validation_history=a['n_prev_nonempty'],world=w,ram_free_gib=mem()));print('FIN',out.name,flush=True)
if __name__=='__main__': main()
