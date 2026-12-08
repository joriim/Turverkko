"""Kokeilu: LIFE-haku GitHubin palvelimelta sekä EURA 2014:n ja mmm.fi:n saavutettavuus.
Ajetaan työnkulussa Automaattihaku (kokeilu = true, skripti = kokeile_koneluettavat.py)."""
import csv, subprocess, sys, urllib.request
from pathlib import Path
HERE = Path(__file__).parent
OUT = HERE.parents[1] / "hakulahteet" / "automaattihaku"
for u in ["https://www.eura2014.fi/rrtiepa/", "https://eura2014.fi/", "https://mmm.fi/maankayttosektorin-ilmastosuunnitelma/hankkeet",
          "https://webgate.ec.europa.eu/life/publicWebsite/search"]:
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Turverkko/1.0"}), timeout=40) as r:
            print("SAAVUTETTAVUUS", r.status, u, len(r.read()))
    except Exception as e:
        print("SAAVUTETTAVUUS virhe", u, type(e).__name__, str(e)[:100])
print("\n===== life.py", flush=True)
try:
    subprocess.run([sys.executable, str(HERE / "life.py")], check=False, timeout=1800)
except subprocess.TimeoutExpired:
    print("aikaraja ylittyi")
for f in sorted(OUT.glob("3-life-*.csv")):
    rows = list(csv.DictReader(open(f, encoding="utf-8")))
    print(f.name, len(rows), "riviä")
    for row in rows:
        print(" |", row["alku"], "|", row["maa"], "|", row["budjetti_eur"], "|", row["toteuttaja"][:40], "|", row["hanke_nimi"][:100], flush=True)
