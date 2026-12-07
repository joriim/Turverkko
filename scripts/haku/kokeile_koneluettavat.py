"""Kokeilu: aja uudet selvitetyt haut (EURA 2021, ESfondi, DVS) ja tulosta tulosten alku lokiin.
Ajetaan työnkulussa Automaattihaku (kokeilu = true, skripti = kokeile_koneluettavat.py)."""
import csv, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
OUT = HERE.parents[1] / "hakulahteet" / "automaattihaku"
for s, pre in [("eura2021.py", "5-eura2021"), ("esfondi.py", "14-esfondi"), ("dvs.py", "20-dvs")]:
    print(f"\n===== {s}", flush=True)
    subprocess.run([sys.executable, str(HERE / s)], check=False)
    for f in sorted(OUT.glob(f"{pre}-*.csv")):
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        print(f.name, len(rows), "riviä")
        for row in rows:
            print(" |", row["alku"], "|", row["rahasto"], "|", row["toteuttaja"][:40], "|", row["hanke_nimi"][:110])
