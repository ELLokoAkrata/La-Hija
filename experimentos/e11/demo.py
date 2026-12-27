"""E11-A: adaptación pública del explorador. Corpus sintético y pesos opcionales.
No consulta red, no modifica fuentes, no ejecuta herramientas externas ni SLM.
"""
import argparse, collections, difflib, hashlib, html, json, math, random, re, sqlite3, time, unicodedata, zipfile
from pathlib import Path
import psutil

ROOT=Path(__file__).resolve().parent
THEMES='ausencia transformacion percepcion memoria reentrada relacion contradiccion lenguaje codigo cuerpo herramienta evidencia error tiempo libertad imagen caos afecto estructura identidad colectivo limites incertidumbre materia'.split()
MODES=('bm25','cooc','frecuencia','red','azar','forma')
DEFAULT={'bm25':0.,'cooc':.08,'frecuencia':.01,'red':.5,'azar':.5,'forma':.6}
FLOOR=3*2**28

def normalize(text):
    return ' '.join(re.findall(r'[^\W_]+',''.join(c for c in unicodedata.normalize('NFD',text.lower()) if unicodedata.category(c)!='Mn')))
def terms(value):
    result=list(dict.fromkeys(normalize(x) for x in value.split(',') if x.strip()))
    if any(not x or len(x)>64 or len(x.split())>6 for x in result):raise ValueError('Término inválido')
    return result

def sha(raw):return hashlib.sha256(raw).hexdigest()
class Guard:
    def __init__(self):
        self.start=time.perf_counter();self.proc=psutil.Process();self.minimum=2**64;self.rss=0;self.sample()
    def sample(self):
        self.minimum=min(self.minimum,psutil.virtual_memory().available);self.rss=max(self.rss,self.proc.memory_info().rss)
        if self.minimum<FLOOR or time.perf_counter()-self.start>120:raise RuntimeError('Guardia de recursos: pausa sin reducir límites')
    def report(self):
        self.sample();return {'elapsed_ms':round(1000*(time.perf_counter()-self.start),3),'min_available_bytes':self.minimum,'peak_rss_bytes':self.rss,'slm_calls':0,'slm_tokens':0}

def load_corpus(path,sources,guard):
    if path.stat().st_size>4*1024*1024:raise ValueError('Corpus demasiado grande para esta demo')
    raw=path.read_bytes();rows=json.loads(raw)
    if not isinstance(rows,list) or not 1<=len(rows)<=5000:raise ValueError('Corpus: 1–5000 registros')
    seen=set();out=[]
    for row in rows:
        guard.sample()
        if not isinstance(row,dict) or set(row)!={'id','source','text'}:raise ValueError('Esquema: id/source/text')
        if not all(isinstance(row[k],str) for k in row):raise ValueError('Campos deben ser texto')
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',row['id']) or row['id'] in seen or not 1<=len(row['text'])<=640:raise ValueError('ID o texto inválido; un fragmento por registro')
        seen.add(row['id'])
        if row['source'] in sources:out.append(row)
    if not out:raise ValueError('Ningún fragmento de fuentes seleccionadas')
    return out,sha(raw)

def q(s):return '"'+s.replace('"','""')+'"'
class Index:
    def __init__(self,rows):
        self.rows={i+1:r for i,r in enumerate(rows)};self.db=sqlite3.connect(':memory:')
        self.db.execute("CREATE VIRTUAL TABLE docs USING fts5(body, tokenize='unicode61 remove_diacritics 2')")
        self.db.executemany('INSERT INTO docs(rowid,body) VALUES(?,?)',((i,r['text']) for i,r in self.rows.items()))
    def hits(self,a):return {r[0] for r in self.db.execute('SELECT rowid FROM docs WHERE docs MATCH ?',(q(a),))}
    def evidence(self,a,b=None,limit=2):
        expr=q(a)+(' AND '+q(b) if b else '')
        return [{'id':self.rows[i]['id'],'source':self.rows[i]['source'],'text':self.rows[i]['text'],'bm25_cost':round(c,7),'sha256':sha(self.rows[i]['text'].encode())} for i,c in self.db.execute('SELECT rowid,bm25(docs) FROM docs WHERE docs MATCH ? ORDER BY 2,rowid LIMIT ?',(expr,limit))]
    def close(self):self.db.close()

def net(path=None,seed=21):
    if path is None:
        rng=random.Random(seed)
        return ([rng.gauss(0,math.sqrt(2/65)) for _ in range(49*16)],[0]*16,[rng.gauss(0,math.sqrt(2/40)) for _ in range(16*24)],[0]*24)
    import numpy as np
    if path.stat().st_size>2*1024*1024:raise ValueError('Checkpoint demasiado grande')
    with zipfile.ZipFile(path) as archive:
        if sum(i.file_size for i in archive.infolist())>2*1024*1024:raise ValueError('Checkpoint expandido demasiado grande')
    with np.load(path,allow_pickle=False) as z:
        if z['themes'].tolist()!=THEMES:raise ValueError('Vocabulario E01 incompatible')
        result=[]
        for k,shape in (('W1',(49,16)),('b1',(16,)),('W2',(16,24)),('b2',(24,))):
            a=z[k]
            if a.shape!=shape or not np.isfinite(a).all():raise ValueError('Forma/pesos no válidos')
            result.append(a.ravel().tolist())
    return result

def predict(weights,term,lineage):
    w,b,v,c=weights;i=THEMES.index(term)
    h=[math.tanh(w[i*16+j]+b[j]+(w[48*16+j] if lineage=='b' else 0)) for j in range(16)]
    logits=[c[j]+sum(x*v[t*24+j] for t,x in enumerate(h)) for j in range(24)]
    return {k:1/(1+math.exp(-max(-60,min(60,z)))) for k,z in zip(THEMES,logits)}

def explore(index,settings,method,guard,weights=None):
    start=time.perf_counter();terms_=list(dict.fromkeys(THEMES+settings['extra']+settings['seeds']))
    postings={a:index.hits(a) for a in terms_};vocab=collections.Counter()
    if method=='forma':
        for r in index.rows.values():vocab.update(set(w for w in normalize(r['text']).split() if len(w)>=4 and w.isalpha()))
    queue=collections.deque([[s] for s in settings['seeds']]);seen=set();edges=[];res=[];steps=queries=0
    def lookup(a,b=None):
        nonlocal queries
        queries+=1;return index.evidence(a,b,settings['citas'])
    def residue(path,reason,**kw):res.append({'path':path,'reason':reason,**kw})
    while queue and steps<settings['presupuesto']:
        guard.sample();path=queue.popleft();cur=path[-1]
        if cur in seen:residue(path,'repetición, no expandida');continue
        seen.add(cur);steps+=1
        if len(path)==1:
            ev=lookup(cur);edges.append({'path':path,'score':None,'status':'coincidencia' if ev else 'insuficiente','evidence':ev,'reentry':False})
        if method=='bm25':continue
        if method in ('red','azar'):
            if cur not in THEMES:residue(path,'fuera de las 24 entradas E01');continue
            scores=predict(weights,cur,settings['linaje'])
        elif method=='forma':
            candidates=set(terms_)|{w for w,n in vocab.items() if n>=2 and abs(len(w)-len(cur))<=2}
            scores={w:difflib.SequenceMatcher(None,cur,w,autojunk=False).ratio() for w in candidates}
        elif method=='cooc':
            a=postings[cur];scores={k:len(a&v)/math.sqrt(len(a)*len(v)) for k,v in postings.items() if a and v}
        else:scores={k:len(v)/len(index.rows) for k,v in postings.items()}
        scores.pop(cur,None);rank=sorted(((k,v) for k,v in scores.items() if v>0 and v>=settings['umbrales'][method]),key=lambda kv:(-kv[1],kv[0]))
        if not rank:residue(path,'sin propuestas sobre el umbral')
        if len(rank)>settings['ramas']:residue(path,'corte por ramificación',omitted=len(rank)-settings['ramas'])
        for nxt,score in rank[:settings['ramas']]:
            guard.sample()
            if steps>=settings['presupuesto']:residue(path+[nxt],'presupuesto agotado');break
            steps+=1;route=path+[nxt];ev=lookup(cur,nxt);loop=nxt in path;a,b=index.hits(cur),index.hits(nxt)
            edges.append({'path':route,'score':round(score,7),'status':'coaparición sin evaluar' if ev else 'insuficiente','evidence':ev,'reentry':loop,'psi':{'antes':len(a),'despues':len(b),'compartidos':len(a&b),'nuevos':len(b-a),'perdidos':len(a-b)}})
            if not ev:residue(route,'sin fragmento conjunto')
            if loop:residue(route,'reentrada al camino, detener ciclo')
            elif len(route)-1>=settings['profundidad']:residue(route,'tope de profundidad')
            elif ev or method=='forma':queue.append(route)
    for p in queue:residue(p,'frontera pendiente')
    for i,e in enumerate(edges,1):e['key']=f'{method.upper()}-{i}'
    return {'method':method,'edges':edges,'residues':res,'queries':queries,'steps':steps,'elapsed_ms':round(1000*(time.perf_counter()-start),3)}

def render(d):
    esc=html.escape; c=d['settings'];parts=['<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'"><title>La Hija / E11-A demo</title><style>body{background:#040008;color:#fff0f0;font:15px/1.7 Consolas,monospace;max-width:1080px;margin:auto;padding:24px;overflow-wrap:anywhere}h1,h2,a{color:#aaff00}header{border-top:3px solid #00ff41;border-bottom:1px solid #442244}small{color:#b8a7ba}details{border:1px solid #442244;border-left:3px solid #ffb000;background:#0a000f;margin:7px 0;padding:8px}details.insuficiente{border-left-color:#b675c8}summary{cursor:pointer}blockquote,pre{white-space:pre-wrap;background:#0a000f;border-left:2px solid #00b32c;padding:12px}a{display:inline-block;padding:3px}code{color:#00ff41}.badge{color:#00ff41;font-size:12px}footer{border-top:1px solid #442244;margin-top:24px;padding:12px;color:#aaff00}</style><body id="inicio"><header><p class="badge">ESQUIZOAI // LA HIJA / E11-A // EJEMPLO SINTÉTICO</p><h1>Laboratorio de relaciones</h1><p>Semillas: '+esc(' · '.join(c['seeds']))+'</p><p>'+str(d['count'])+' fragmentos · '+esc(', '.join(c['sources']))+' · sin SLM</p></header><p>Las puntuaciones no equivalen a verdad. Las citas son pruebas de coaparición, no de causalidad.</p>']
    for m in d['methods']:
        parts.append(f'<h2 id="{esc(m["method"])}">⊗ {esc(m["method"].upper())}</h2><small>{m["steps"]} pasos · {m["queries"]} búsquedas</small>')
        for e in m['edges']:
            score='' if e['score'] is None else f' · {e["score"]:.4f}'
            parts.append('<details class="'+('insuficiente' if e['status']=='insuficiente' else 'ruta')+'"><summary>'+esc(e['key']+' | '+' → '.join(e['path'])+score+' | '+e['status']+(' | ⟲' if e['reentry'] else ''))+'</summary>')
            if 'psi' in e:parts.append('<p>Ψ '+esc(json.dumps(e['psi'],ensure_ascii=False))+'</p>')
            for v in e['evidence']:parts.append('<blockquote>'+esc(v['text'])+'</blockquote><a href="#fuente-'+esc(v['id'])+'">Abrir fuente '+esc(v['id'])+'</a> <small>BM25 '+str(v['bm25_cost'])+'</small>')
            parts.append('</details>')
        parts.append('<details><summary>⊘ Residuos ('+str(len(m['residues']))+')</summary><ul>'+''.join('<li>'+esc(' → '.join(x['path'])+' · '+x['reason'])+'</li>' for x in m['residues'])+'</ul></details>')
    parts.append('<h2>Fuentes de la sesión</h2>')
    for r in d['sources']:parts.append('<section id="fuente-'+esc(r['id'])+'"><h3>'+esc(r['id']+' / '+r['source'])+'</h3><blockquote>'+esc(r['text'])+'</blockquote><a href="#inicio">↑ Volver</a></section>')
    parts.append('<footer>ESQUIZOAI /// EL LOKO AKRATA × PSYCHO-DOT /// LA HIJA</footer></body></html>');return ''.join(parts)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--corpus',type=Path,default=ROOT/'corpus.json');p.add_argument('--semillas',default='ritual,fuego');p.add_argument('--agregar',default='virtual,incienso');p.add_argument('--fuentes',default='a,b');p.add_argument('--metodos',default='bm25,cooc,frecuencia,azar,forma');p.add_argument('--checkpoint',type=Path);p.add_argument('--linaje',choices=['a','b'],default='a');p.add_argument('--profundidad',type=int,default=2);p.add_argument('--ramas',type=int,default=2);p.add_argument('--presupuesto',type=int,default=16);p.add_argument('--citas',type=int,default=2);p.add_argument('--azar',type=int,default=21);p.add_argument('--umbrales',default='');p.add_argument('--salida',type=Path,default=Path('runs/e11-demo-'+str(time.time_ns())))
    a=p.parse_args(argv);seeds=terms(a.semillas);extra=terms(a.agregar);sources=list(dict.fromkeys(a.fuentes.split(',')));methods=list(dict.fromkeys(a.metodos.split(',')));thresholds=dict(DEFAULT)
    if not 1<=len(seeds)<=6 or len(extra)>32 or not 1<=a.profundidad<=4 or not 1<=a.ramas<=6 or not 2*len(seeds)<=a.presupuesto<=80 or not 1<=a.citas<=5:raise ValueError('Revisa los límites de exploración')
    if not methods or not set(methods)<=set(MODES):raise ValueError('Métodos inválidos')
    if 'red' in methods and a.checkpoint is None:raise ValueError('Red requiere checkpoint E01 sintético generado localmente')
    for pair in a.umbrales.split(',') if a.umbrales else []:
        k,v=pair.split('=');v=float(v)
        if k not in MODES[1:] or not 0<=v<=1:raise ValueError('Umbral inválido')
        thresholds[k]=v
    guard=Guard();rows,digest=load_corpus(a.corpus,sources,guard);index=Index(rows)
    cfg={'seeds':seeds,'extra':extra,'sources':sources,'linaje':a.linaje,'profundidad':a.profundidad,'ramas':a.ramas,'presupuesto':a.presupuesto,'citas':a.citas,'azar':a.azar,'umbrales':thresholds}
    if a.checkpoint and a.checkpoint.stat().st_size>2*1024*1024:raise ValueError('Checkpoint demasiado grande')
    results=[];ck=sha(a.checkpoint.read_bytes()) if a.checkpoint else None
    try:
        for m in methods:results.append(explore(index,cfg,m,guard,net(a.checkpoint if m=='red' else None,a.azar) if m in ('red','azar') else None))
    finally:index.close()
    if a.checkpoint and sha(a.checkpoint.read_bytes())!=ck:raise RuntimeError('Checkpoint cambió')
    d={'schema':'e11-public-demo-v1','kind':'synthetic' if a.corpus.resolve()==(ROOT/'corpus.json').resolve() else 'local_user_corpus','corpus_sha256':digest,'checkpoint_sha256':ck,'count':len(rows),'settings':cfg,'sources':rows,'methods':results,'resources':guard.report()}
    a.salida.mkdir(parents=True,exist_ok=False)
    (a.salida/'resultado.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(a.salida/'LEER.html').write_text(render(d),encoding='utf8')
    print(a.salida/'LEER.html');return d
if __name__=='__main__':main()
