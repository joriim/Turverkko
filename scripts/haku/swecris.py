"""SweCRIS-haku (lähde 10): Ruotsin tutkimusrahoittajien (Formas, Vetenskapsrådet, Vinnova, Energimyndigheten ym.) hankkeet.

Rajapinta vaatii avaimen. Vetenskapsrådet julkaisee kaikille avoimen avaimen sivulla
https://www.vr.se/english/swecris/swecris-api.html ja vaihtaa sitä ajoittain; oman avaimen voi antaa repon
salaisuutena SWECRIS_TOKEN. Haku käyttää vientipäätettä /v1/scp/export (CSV, erotin ;) hakusanoittain, ja rivit
rajataan paikallisesti. Henkilöiden nimiä ei kirjata. Tulos: hakulahteet/automaattihaku/10-swecris-<pvm>.csv.
"""
import csv, datetime, io, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from yhteinen import SCOPE, EXCLUDE, FIELDS, fold, known, write, UA

API = "https://swecris-api.vr.se/v1/scp/export"
PUBLIC = ["VRSwecrisAPI2026-1", "VRSwecrisAPI2025-1", "VRSwecrisAPI2024-1"]
TERMS = ["torvmark", "torvmarker", "torv", "myr", "myrar", "våtmark", "återvätning", "paludikultur", "organogen", "dikad skogsmark",
         "peatland", "peat", "mire", "rewetting", "paludiculture", "sphagnum", "organic soils"]
SV = re.compile(r"torv|\bmyr(ar|en|ens|mark\w*)?\b|våtmark|återvät|paludi|organogen|dikad|peat|\bmires?\b|\bbogs?\b|\bfens?\b|rewet|sphagnum|"
                r"organic soils?|wetland", re.I)
csv.field_size_limit(10_000_000)


def fetch(term, token):
    u = API + "?" + urllib.parse.urlencode({"search": term, "format": "csv"})
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Authorization": "Bearer " + token})
    with urllib.request.urlopen(req, timeout=180) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig", "replace")), delimiter=";"))


def token():
    own = os.environ.get("SWECRIS_TOKEN")
    cands = ([own] if own else []) + PUBLIC
    try:
        page = urllib.request.urlopen(urllib.request.Request("https://www.vr.se/english/swecris/swecris-api.html",
                                                             headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read().decode("utf-8", "replace")
        cands = ([own] if own else []) + re.findall(r"VRSwecrisAPI[\w-]+", page) + PUBLIC
    except Exception:  # noqa: BLE001
        pass
    for t in dict.fromkeys(cands):
        try:
            fetch("paludikultur", t)
            return t
        except urllib.error.HTTPError as e:
            if e.code not in (401, 403):
                raise
    return None


def main():
    today = datetime.date.today().isoformat()
    tok = token()
    if not tok:
        print("SweCRIS: yksikään avain ei kelpaa; aseta SWECRIS_TOKEN tai päivitä PUBLIC-lista", file=sys.stderr)
        write(f"10-swecris-{today}.csv", [])
        return
    urls, names = known()
    hits = {}
    for t in TERMS:
        try:
            rs = fetch(t, tok)
        except Exception as e:  # noqa: BLE001
            print(f"SweCRIS {t}: {type(e).__name__} {e}", file=sys.stderr); rs = []
        print(f"SweCRIS {t}: {len(rs)} riviä", file=sys.stderr)
        for r in rs:
            hits.setdefault(r.get("ProjectId"), r)
        time.sleep(1)
    rows = []
    for pid, r in hits.items():
        name = (r.get("ProjectTitleSv") or r.get("ProjectTitleEn") or "").strip()
        en = (r.get("ProjectTitleEn") or "").strip()
        desc = (r.get("ProjectAbstractSv") or r.get("ProjectAbstractEn") or "").strip()
        blob = " ".join([name, en, desc, r.get("ProjectAbstractEn") or ""])
        if not name or not (SV.search(blob) or SCOPE.search(blob)) or EXCLUDE.search(blob):
            continue
        end = (r.get("ProjectEndDate") or "")[:4]
        if end and end < "2014":
            continue
        url = f"https://www.vr.se/swecris?#/project/{pid}"
        if fold(name) in names or fold(en) in names or url in urls:
            continue
        sek = re.sub(r"[^\d]", "", (r.get("FundingsSek") or "").split(",")[0].split(".")[0])
        funder = r.get("FundingOrganisationNameSv") or r.get("FundingOrganisationNameEn") or ""
        rows.append({
            "lahde": "10", "haettu": today, "hakusana": "SweCRIS-vienti hakusanoilla: " + ", ".join(TERMS),
            "hanke_nimi": name, "maa": "SE", "rahasto": "Kansallinen – " + funder, "alku": (r.get("ProjectStartDate") or "")[:4], "loppu": end,
            "toteuttaja": r.get("CoordinatingOrganisationNameSv") or r.get("CoordinatingOrganisationNameEn") or "",
            "kuvaus": ((f"{en}. " if en and en != name else "") + (f"Rahoitus {int(sek):,} SEK. ".replace(",", " ") if sek else "")
                       + f"Rahoitusmuoto: {r.get('TypeOfAwardDescrSv') or ''}. " + " ".join(desc.split()))[:1700],
            "url": url,
        })
    rows.sort(key=lambda x: (x["alku"], x["hanke_nimi"]))
    print(f"SweCRIS: {len(hits)} osumaa, {len(rows)} ehdokasta", file=sys.stderr)
    write(f"10-swecris-{today}.csv", rows)
    if os.environ.get("TULOSTA_CSV"):
        w = csv.DictWriter(sys.stdout, fieldnames=FIELDS); w.writeheader(); w.writerows({k: r.get(k, "") for k in FIELDS} for r in rows)


if __name__ == "__main__":
    main()
