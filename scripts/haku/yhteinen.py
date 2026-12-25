"""Automaattihakujen yhteiset apufunktiot: HTTP, CSV-muoto ja jo aineistossa olevien hankkeiden tunnistus."""
import csv, json, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "hakulahteet" / "automaattihaku"
UA = "Turverkko/1.0 (+https://github.com/joriim/Turverkko; avoin tutkimusaineisto)"
FIELDS = ["lahde", "haettu", "hakusana", "hanke_nimi", "lyhenne", "maa", "alue", "rahasto", "ohjelmakausi", "alku", "loppu",
          "toteuttaja", "partnerit", "budjetti_eur", "eu_osuus_eur", "kuvaus", "tuotokset", "url"]

# Rajaus on yhdessä paikassa: src/rajaus.py
sys.path.insert(0, str(ROOT / "src"))
from rajaus import SCOPE, EXCLUDE  # noqa: E402,F401


def get(url, params=None, accept="application/json", tries=3, timeout=60):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params, doseq=True)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read()
                return json.loads(body) if "json" in accept else body.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(5 * (i + 1)); continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if i < tries - 1:
                time.sleep(5 * (i + 1)); continue
            raise


def fold(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def known():
    """Jo aineistossa tai tuloskansiossa olevat osoitteet ja nimet (jotta niitä ei ehdoteta uudelleen)."""
    urls, names = set(), set()
    ds = ROOT / "data" / "dataset.json"
    if ds.exists():
        d = json.loads(ds.read_text(encoding="utf-8"))
        for p in d.get("projects", []) + d.get("context", []):
            names.add(fold(p.get("name")))
            urls.update(u for u in [p.get("url")] + p.get("urls", []) if u)
        for r in d.get("removed", []):
            names.add(fold(r.get("name")))
    for f in list((ROOT / "hakulahteet" / "tulokset").glob("*.csv")) + list(OUT.glob("*.csv")):
        with open(f, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                names.add(fold(r.get("hanke_nimi"))); urls.add(r.get("url", ""))
    return urls, names


KASITELLYT = OUT / "kasitellyt.csv"
KASITELLYT_FIELDS = ["lahde", "hanke_nimi", "paatos", "peruste", "pvm", "url"]


def kasitellyt():
    """Aiemmin käsitellyt ehdokkaat: (lähde, nimi) -avaimet ja yksilöivät osoitteet. Ks. automaattihaku/README.md."""
    keys, urls = set(), set()
    if KASITELLYT.exists():
        with open(KASITELLYT, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                keys.add((r["lahde"], fold(r["hanke_nimi"])))
                if r.get("url"):
                    urls.add(r["url"])
    return keys, urls


def uudet(rows):
    """Pudottaa rivit, jotka on jo käsitelty (kasitellyt.csv) tai joiden yksilöivä osoite on jo aineistossa."""
    keys, done_urls = kasitellyt()
    data_urls, _ = known()
    counts = {}
    for r in rows:
        counts[r.get("url", "")] = counts.get(r.get("url", ""), 0) + 1
    out = []
    for r in rows:
        u = r.get("url", "")
        specific = u and counts[u] == 1  # sama osoite usealla rivillä = lähteen yleinen hakusivu, ei tunniste
        if (str(r.get("lahde", "")), fold(r.get("hanke_nimi"))) in keys or (specific and (u in done_urls or u in data_urls)):
            continue
        out.append(r)
    return out


def write(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    n = len(rows)
    rows = uudet(rows)
    if n != len(rows):
        print(f"{name}: {n - len(rows)} aiemmin käsiteltyä ehdokasta jätetty pois", file=sys.stderr)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    print(f"{path.relative_to(ROOT)}: {len(rows)} riviä", file=sys.stderr)
    return path
