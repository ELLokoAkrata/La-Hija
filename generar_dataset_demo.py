"""Generate a deterministic synthetic teaching corpus.
No original conversations, no text extraction, no network.
"""
import hashlib,json,random
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent
THEMES=["ausencia","transformacion","percepcion","memoria","reentrada","relacion","contradiccion","lenguaje","codigo","cuerpo","herramienta","evidencia","error","tiempo","libertad","imagen","caos","afecto","estructura","identidad","colectivo","limites","incertidumbre","materia"]
def generate():
    rng=random.Random(20261225)
    rows=[]
    for g in range(30):
        split="train" if g<18 else "val" if g<24 else "test"
        lineage="psycho_bot" if g%2==0 else "sub_velum"
        # Arbitrary synthetic associations, explicitly designed to depend on current and prior context.
        previous=[]
        for i in range(6):
            k=rng.randrange(len(THEMES));other=(k+3+g%2)%24
            prompt=[THEMES[k],THEMES[other]]
            target={THEMES[(k+1)%24],THEMES[(k+5)%24],THEMES[(other+2)%24]}
            if previous:target.add(THEMES[(THEMES.index(previous[0])+7)%24])
            if rng.random()<.25:target.add(THEMES[rng.randrange(24)])
            target=sorted(target)
            rows.append(dict(id=f"syn-{g:02d}-{i:02d}",group=f"syn-{g:02d}",split=split,lineage=lineage,input=prompt,previous=list(previous),target=target))
            previous=target
    return rows
def main():
    rows=generate()
    b=("\n".join(json.dumps(r,ensure_ascii=False,sort_keys=True) for r in rows)+"\n").encode()
    f=P/"dataset.jsonl";m=P/"dataset_manifest.json"
    if f.exists() or m.exists():
        if not f.exists() or not m.exists() or f.read_bytes()!=b:raise SystemExit("Dataset diferente: no sobrescribir. Genere en una copia limpia.")
        print("Dataset sintético previo idéntico.");return
    f.write_bytes(b)
    data={"kind":"synthetic_teaching_only","seed":20261225,"themes":THEMES,"counts":dict(Counter(r["split"] for r in rows)),
       "dataset_sha256":hashlib.sha256(b).hexdigest(),"objective":"predecir asociaciones deliberadamente programadas, no calidad ni verdad"}
    m.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Dataset SINTETICO",len(rows),"filas",data["counts"])
if __name__=="__main__":main()
