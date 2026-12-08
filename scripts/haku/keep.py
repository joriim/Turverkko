"""keep.eu-haku (lähde 4): Interreg-hankkeet.

Rajapinta selvitettiin hakusivun verkkoliikenteestä ja sivun omasta koodista 7.12.2026 (scripts/haku/rajapinnat/keep.md):
- POST https://keep.eu/api/search/projects/?page=N, runko {"search": {"list": [sana], "type": null, "rawSearchString": sana}}
  palauttaa 6 hanketta sivulla (nimi, kuvaus, ohjelma),
- GET https://keep.eu/api/project/<id>/ palauttaa hankkeen kaikki tiedot (kumppanit maineen, budjetti, päivämäärät).
Haku vertaa merkkijonoa sanan sisältä, joten osumat seulotaan kuvauksesta yhteisellä rajauksella. Mukaan vain hankkeet,
joissa on kumppani Suomesta, Ruotsista, Virosta, Latviasta, Irlannista tai Saksasta.
Tulos: hakulahteet/automaattihaku/4-keep-<pvm>.csv tarkistettavaksi. Ei muuta aineistoa.
"""
import datetime, json, re, sys, time, urllib.request
from yhteinen import SCOPE, EXCLUDE, fold, known, write, UA

API = "https://keep.eu/api"
# Lyhyet sanat (fen, suo, myr, bog) osuvat merkkijonona tuhansiin hankkeisiin, joten niitä ei käytetä
TERMS = ["peatland", "peat ", "mire", "bogs", "wetland", "rewetting", "paludiculture", "organic soil", "soil carbon",
         "carbon farming", "turve", "torvmark", "kūdr", "Moorschutz", "Moorböden"]
MAX_PAGES, BUDGET_S = 25, 18 * 60
COUNTRY = {"Finland": "FI", "Sweden": "SE", "Estonia": "EE", "Latvia": "LV", "Ireland": "IE", "Germany": "DE"}


def req(url, body=None):
    for i in range(3):
        try:
            r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                       headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"})
            with urllib.request.urlopen(r, timeout=90) as f:
                return json.loads(f.read())
        except Exception as e:  # noqa: BLE001
            print(f"keep.eu {url[-50:]}: {type(e).__name__} {e}", file=sys.stderr)
            time.sleep(15 * (i + 1))
    return None


def tr(obj, key):
    t = obj.get("translations") or {}
    for lang in ("en", *t.keys()):
        v = (t.get(lang) or {}).get(key)
        if v:
            return v.strip()
    return ""


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    hits, t0 = {}, time.time()
    for term in TERMS:
        page, pages = 1, 1
        while page <= pages and page <= MAX_PAGES and time.time() - t0 < BUDGET_S:
            d = req(f"{API}/search/projects/?page={page}", {"search": {"list": [term], "type": None, "rawSearchString": term}})
            if not d:
                break
            pages = d.get("total_pages") or 1
            for p in d.get("results", []):
                hits.setdefault(p["id"], (p, set()))[1].add(term)
            page += 1
            time.sleep(1.5)
    rows = []
    for pid, (p, terms) in hits.items():
        name, desc = tr(p, "name"), tr(p, "description")
        if not SCOPE.search(name + " " + desc + " " + (p.get("acronym") or "")) or EXCLUDE.search(name + " " + desc):
            continue
        url = f"https://keep.eu/projects/{pid}/{p.get('seo_name') or ''}"
        if url in urls or fold(name) in names or fold(p.get("acronym") or "-") in names:
            continue
        d = req(f"{API}/project/{pid}/")
        time.sleep(1.5)
        if not d:
            continue
        parts = []
        for ps in d.get("partnerships") or []:
            org = ps.get("partner") or {}
            nm = ((org.get("translations") or {}).get("en") or {}).get("name_translated") or org.get("name") or ""
            cc = COUNTRY.get(((org.get("country") or {}).get("title")) or "", "")
            reg = json.dumps(ps.get("region") or "", ensure_ascii=False)
            if cc == "DE" and re.search(r"\bDE9", reg):
                cc = "DE-NI"
            parts.append((ps.get("type") or "", nm.strip(), cc))
        if not any(c for _, _, c in parts):
            continue
        lead = next((x for x in parts if "lead" in x[0].lower()), parts[0] if parts else ("", "", ""))
        ccs = sorted({c for _, _, c in parts if c})
        rows.append(dict(
            lahde="4", haettu=today, hakusana="; ".join(sorted(terms)), hanke_nimi=name or d.get("acronym", ""), lyhenne=d.get("acronym") or "",
            maa=lead[2] or (ccs[0] if len(ccs) == 1 else "EU"), alue="", rahasto="Interreg",
            ohjelmakausi=((d.get("programme") or {}).get("period") or {}).get("title", ""), alku=d.get("start_date") or "", loppu=d.get("end_date") or "",
            toteuttaja=lead[1], partnerit="; ".join(f"{n} ({c})" if c else n for t, n, c in parts if (t, n, c) != lead),
            budjetti_eur=d.get("total_budget") or "", eu_osuus_eur=d.get("eu_funding") or d.get("erdf_budget") or "",
            kuvaus=(desc[:1800] + f" Ohjelma: {(p.get('programme') or {}).get('title', '')}.")[:2000],
            tuotokset=(d.get("project_outputs") or d.get("deliverable") or "")[:1000], url=url))
    rows.sort(key=lambda r: (r["alku"], r["hanke_nimi"]))
    print(f"keep.eu: {len(hits)} osumaa, {len(rows)} uutta rajaukseen osuvaa", file=sys.stderr)
    write(f"4-keep-{today}.csv", rows)


if __name__ == "__main__":
    main()
