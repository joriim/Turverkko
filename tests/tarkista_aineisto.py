"""Aineiston eheystarkistus. Virheet pysäyttävät CI:n; varoitukset ja täyttöasteet tulostetaan ja kirjoitetaan
tiedostoon analysis/laatu.md, josta näkee, mistä lähteistä tietoja puuttuu eniten.

  python tests/tarkista_aineisto.py
"""
import ast, csv, datetime, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "haku"))
D = json.loads((ROOT / "data" / "dataset.json").read_text(encoding="utf-8"))
P = D["projects"]
errors, warnings = [], []
NOW = datetime.date.today().year

# 1 Tunnisteet ja pakolliset kentät
ids = Counter(p["id"] for p in P)
errors += [f"tunniste kahdesti: {i}" for i, n in ids.items() if n > 1]
countries = set(D["countries"]) if isinstance(D["countries"], dict) else {c.get("id") or c.get("code") for c in D["countries"]}
for p in P:
    for k in ("id", "name", "country", "rajaus"):
        if not p.get(k):
            errors.append(f"{p.get('id')}: kenttä {k} puuttuu")
    if p.get("country") not in countries:
        errors.append(f"{p['id']}: tuntematon maa {p.get('country')}")
    if p.get("rajaus") not in ("turvemaa", "maaperä"):
        errors.append(f"{p['id']}: tuntematon rajaus {p.get('rajaus')}")
    s, e = p.get("start"), p.get("end")
    for lab, y in (("alku", s), ("loppu", e)):
        if y is not None and not (1990 <= int(y) <= NOW + 12):
            errors.append(f"{p['id']}: {lab}vuosi {y} ei ole uskottava")
    if s and e and int(e) < int(s):
        errors.append(f"{p['id']}: loppuvuosi {e} ennen alkuvuotta {s}")
    for u in [p.get("url")] + (p.get("urls") or []):
        if u and not re.match(r"https?://\S+$", u):
            errors.append(f"{p['id']}: virheellinen osoite {u!r}")
    t, eu = p.get("eur_total"), p.get("eur_eu")
    if t is not None and t < 0:
        errors.append(f"{p['id']}: negatiivinen budjetti")
    if t and eu and eu > t * 1.01:
        warnings.append(f"{p['id']}: EU-osuus {eu} suurempi kuin kokonaisbudjetti {t}")
    if t and t > 150_000_000:
        warnings.append(f"{p['id']}: poikkeuksellisen suuri budjetti {t:,.0f} €")
    if not p.get("url"):
        warnings.append(f"{p['id']}: lähdeosoite puuttuu ({p['name'][:50]})")

# 2 Linkit osoittavat olemassa oleviin solmuihin
nodes = set(ids) | {h["id"] for h in D["hubs"]} | {o["id"] for o in D["orgs"]} | {c["id"] for c in D.get("context", [])} \
    | {x["id"] for x in D.get("pubs", []) if isinstance(x, dict) and "id" in x} | set(D["themes"] if isinstance(D["themes"], dict) else [t["id"] for t in D["themes"]]) \
    | {x["id"] for x in D["programmes"] if isinstance(x, dict)} | countries
for l in D["links"]:
    a, b = l.get("a"), l.get("b")
    for x in (a, b):
        if x not in nodes:
            errors.append(f"särmä viittaa puuttuvaan solmuun: {x}"); break

# 3 Tuonnin käsin ylläpidetyt taulut viittaavat olemassa oleviin hankkeisiin
src = (ROOT / "src" / "tuonti.py").read_text(encoding="utf-8")
tree = ast.parse(src)
tables = {t.targets[0].id: ast.literal_eval(t.value) for t in tree.body
          if isinstance(t, ast.Assign) and isinstance(t.targets[0], ast.Name) and t.targets[0].id in ("MATCH_EXISTING", "SOURCE_PREFIX")}
known_ids = set(ids) | {c["id"] for c in D.get("context", [])} | {d_.get("id") for d_ in D.get("removed", [])}
for k, v in tables.get("MATCH_EXISTING", {}).items():
    if v not in known_ids:
        errors.append(f"MATCH_EXISTING: {k[:50]} → {v}, jota ei ole aineistossa")
used = {f.name.split("-")[0] for f in (ROOT / "hakulahteet" / "tulokset").glob("*.csv")}
for s_ in sorted(used - set(tables.get("SOURCE_PREFIX", {})), key=lambda x: (len(x), x)):
    if s_.isdigit():
        errors.append(f"SOURCE_PREFIX: lähteelle {s_} ei ole tunnisteen etuliitettä")
an = (ROOT / "scripts" / "analyze.py").read_text(encoding="utf-8")
for a, b in re.findall(r'frozenset\(\{"([^"]+)", "([^"]+)"\}\)', an):
    for x in (a, b):
        if x not in known_ids:
            warnings.append(f"NOT_DUPLICATE viittaa poistuneeseen hankkeeseen {x}")

# 4 Lähderekisteri ja tulostiedostot
reg = list(csv.DictReader(open(ROOT / "hakulahteet" / "lahteet.csv", encoding="utf-8")))
nums = Counter(r["nro"] for r in reg)
errors += [f"lahteet.csv: numero {n} kahdesti" for n, c in nums.items() if c > 1]
for s_ in used:
    if s_.isdigit() and s_ not in nums:
        errors.append(f"tulostiedostolla on lähde {s_}, jota ei ole lähderekisterissä")
from yhteinen import FIELDS  # noqa: E402
for f in sorted((ROOT / "hakulahteet" / "tulokset").glob("*.csv")):
    with open(f, encoding="utf-8-sig") as fh:
        head = next(csv.reader(fh), [])
    if head != FIELDS:
        errors.append(f"{f.name}: sarakkeet eivät vastaa tuontipohjaa")
kas = ROOT / "hakulahteet" / "automaattihaku" / "kasitellyt.csv"
if kas.exists():
    with open(kas, encoding="utf-8") as fh:
        for i, r in enumerate(csv.DictReader(fh), 2):
            if not r.get("lahde") or not r.get("hanke_nimi") or not (r.get("paatos") or "").startswith("hylätty"):
                errors.append(f"kasitellyt.csv rivi {i}: lähde, nimi tai päätös puuttuu")

# 5 Täyttöasteet lähteittäin
by = defaultdict(list)
for p in P:
    by[(p.get("imported_from") or "käsin koottu").split("-20")[0]].append(p)
for k in by:
    n = k.split("-")[0]
    if n.isdigit() and n in nums and next(r for r in reg if r["nro"] == n)["aineistossa"] != "kyllä":
        warnings.append(f"lahteet.csv: lähteestä {n} on hankkeita aineistossa, mutta sarake aineistossa ≠ kyllä")
cols = [("alku", "start"), ("loppu", "end"), ("toteuttaja", "lead"), ("budjetti", "eur_total"), ("kuvaus", "description"), ("osoite", "url")]
lines = ["# Aineiston laatu", "", f"_Tuotettu skriptillä `tests/tarkista_aineisto.py`. Hankkeita {len(P)}, virheitä {len(errors)}, varoituksia {len(warnings)}._", "",
         "## Täyttöaste lähteittäin (%)", "", "| Lähde | Hankkeita | " + " | ".join(c for c, _ in cols) + " |", "|---|---|" + "---|" * len(cols)]
def pct(ps, k):
    return round(100 * sum(1 for p in ps if p.get(k) not in (None, "", [])) / len(ps))
for k in sorted(by, key=lambda k: -len(by[k])):
    lines.append(f"| {k} | {len(by[k])} | " + " | ".join(str(pct(by[k], f)) for _, f in cols) + " |")
lines.append(f"| **Kaikki** | {len(P)} | " + " | ".join(str(pct(P, f)) for _, f in cols) + " |")
if warnings:
    lines += ["", "## Varoitukset", ""] + [f"- {w}" for w in warnings]
(ROOT / "analysis" / "laatu.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

for w in warnings:
    print("VAROITUS", w)
for e in errors:
    print("VIRHE", e)
print(f"{len(P)} hanketta: {len(errors)} virhettä, {len(warnings)} varoitusta; täyttöasteet: analysis/laatu.md")
sys.exit(1 if errors else 0)
