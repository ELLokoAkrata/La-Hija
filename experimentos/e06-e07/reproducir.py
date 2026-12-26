"""Execute the public synthetic lab; no API, no Ollama, no private data."""
import argparse,datetime,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--smoke",action="store_true");ap.add_argument("--out",type=Path,default=P/"runs");args=ap.parse_args()
    dest=args.out.resolve()/datetime.datetime.now().strftime("publico-%Y%m%d-%H%M%S")
    dest.mkdir(parents=True,exist_ok=False)
    for name in ("etapa6","etapa6ii","etapa6iii","etapa7","etapa7ii"):
        subprocess.run([sys.executable,"-B",str(P/(name+".py")),"--selftest"],check=True,cwd=P)
        cmd=[sys.executable,"-B",str(P/(name+".py")),"--out",str(dest)]
        if args.smoke and name!="etapa7":cmd.extend(["--epochs","3"])
        subprocess.run(cmd,check=True,cwd=P)
    print("PUBLIC LAB OK",dest)
if __name__=="__main__":main()
