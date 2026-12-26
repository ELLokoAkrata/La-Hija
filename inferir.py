"""Reproduce a saved inference; never trains or modifies weights."""
import argparse
import hashlib
from pathlib import Path
from entrenar import load, forward, metrics, np, P

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--id', required=True, help='ID de fila del corpus sintético')
parser.add_argument('--pilot',required=True,help='Ruta al run de etapa I')
parser.add_argument('--variant', choices=['con_memoria','sin_memoria'], default='con_memoria')
parser.add_argument('--seed', type=int, choices=[21,42,73], default=21)
args = parser.parse_args()
_, rows, themes, X, Y = load()
i = next((i for i,r in enumerate(rows) if r['id']==args.id), None)
if i is None: parser.error('ID desconocido')
r=rows[i]
x=X[i:i+1].copy()
if args.variant=='sin_memoria': x[:,len(themes):2*len(themes)]=0
path=Path(args.pilot).resolve()/f'{args.variant}-s{args.seed}.npz'
before=hashlib.sha256(path.read_bytes()).hexdigest()
with np.load(path,allow_pickle=False) as checkpoint:
    assert checkpoint['themes'].tolist()==themes, 'Orden de conceptos distinto'
    weights=[checkpoint[k] for k in ('W1','b1','W2','b2')]
_,_,p=forward(x,weights)
print(f'{args.variant} | semilla {args.seed} | {r["split"]} | {r["id"]}')
print(f'Entrada: {", ".join(r["input"])} | Memoria: {", ".join(r["previous"]) or "(vacia)"} | Linaje: {r["lineage"]}')
print('Predicciones: concepto, probabilidad, presencia en respuesta historica')
for j in np.argsort(-p[0]):
    print(f'{themes[j]:16} {p[0,j]:.6f}  {"SI" if Y[i,j] else "NO"}')
print('Objetivo historico:', ', '.join(r['target']))
print('Metricas (umbral 0.5):', metrics(p,Y[i:i+1]))
assert before==hashlib.sha256(path.read_bytes()).hexdigest()
print('Checkpoint SHA256 (sin cambios):',before)
