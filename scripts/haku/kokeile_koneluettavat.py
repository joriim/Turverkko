"""Kokeilu, vaihe 4: RTK:n Excel-taulukoiden sarakkeet ja turveosumat sekä Projektatlas Niedersachsenin moorhankkeet."""
import io, json, re, sys, urllib.request, zipfile
sys.path.insert(0, "scripts/haku")
from xlsx_lue import sheets
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
def get(u, n=80_000_000):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=180).read(n)
EE = re.compile(r"\bturba\w*|\bturvas\w*|\braba(de|d|s|l|st|le|ala|alad|alade|metsa)?\b|\bsoo(d|de|ala|alad|alade|alal|st|s|le|metsa\w*|taim\w*|elupaik\w*|kooslus\w*|stik\w*|niidu\w*)?\b|\bmärgal\w*|\bmadalsoo\w*|\bsiirdesoo\w*|\bpaludi\w*|peat|\bmire|\bbog\b|wetland", re.I)
z = zipfile.ZipFile(io.BytesIO(get("https://pilv.rtk.ee/s/Mig46PpedQosEam/download")))
for name in z.namelist():
    if not name.endswith(".xlsx") or "2004-2006" in name or "Vaimne" in name:
        continue
    for sh, rows in sheets(io.BytesIO(z.read(name))).items():
        hi = next((i for i, r in enumerate(rows[:15]) if sum(1 for c in r if re.search(r"nimi|nimetus|summa|saaja", c, re.I)) >= 2), 0)
        head = rows[hi] if rows else []
        hits = [r for r in rows[hi + 1:] if EE.search(" ".join(r))]
        print(f"\nRTK {name.split('/')[-1]} | {sh} | rivejä {len(rows)} | otsikkorivi {hi}: {head}")
        print(f"  osumia {len(hits)}")
        for r in hits[:400]:
            print("  OSUMA", json.dumps(dict(zip(head, r)), ensure_ascii=False)[:700])
DE = re.compile(r"moor|torf|paludi|wiedervern|vernässung|feuchtgebiet|organische böden|bodenschutz|boden", re.I)
g = json.loads(get("https://projektatlas.europa-fuer-niedersachsen.de/sites/default/files/dd_map/geojson.json"))
print("\nATLAS kohteita", len(g), "kentät", sorted(g[0]))
for p in g:
    if DE.search(p.get("title", "")):
        print("  ATLASOSUMA", json.dumps(p, ensure_ascii=False))
