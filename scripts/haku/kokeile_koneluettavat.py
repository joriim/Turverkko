"""Kokeilu: aja selaimella selvitetyt haut (keep.eu, maaseutuverkosto, DVS, EURA 2021, ESfondi) ja tulosta tulokset lokiin.
Ajetaan työnkulussa Automaattihaku (kokeilu = true, skripti = kokeile_koneluettavat.py)."""
import csv, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
OUT = HERE.parents[1] / "hakulahteet" / "automaattihaku"
for s, pre, lim in [("keep.py", "4-keep", 1500), ("maaseutuverkosto.py", "6-maaseutu", 1500),
                    ("dvs.py", "20-dvs", 2400), ("esfondi.py", "14-esfondi", 3000), ("rajapinnat/rakenne.py", "-", 300)]:
    print(f"\n===== {s}", flush=True)
    try:
        subprocess.run([sys.executable, str(HERE / s)], check=False, timeout=lim)
    except subprocess.TimeoutExpired:
        print("aikaraja ylittyi", flush=True)
    for f in sorted(OUT.glob(f"{pre}-*.csv")):
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        print(f.name, len(rows), "riviä")
        for row in rows:
            print(" |", row["alku"], "|", row["maa"], "|", row["toteuttaja"][:40], "|", row["hanke_nimi"][:110], flush=True)
