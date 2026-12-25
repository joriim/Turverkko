"""SweCRIS-haku (lähde 10): Ruotsin tutkimusrahoittajien (Formas, Vetenskapsrådet, Vinnova, Energimyndigheten ym.) hankkeet.

Rajapinta vaatii avaimen. Vetenskapsrådet julkaisee kaikille avoimen avaimen sivulla
https://www.vr.se/english/swecris/swecris-api.html ja vaihtaa sitä ajoittain; oman avaimen voi antaa repon
salaisuutena SWECRIS_TOKEN. Haku lataa vientipäätteestä /v1/scp/export koko tietokannan (CSV, erotin ;) ja rajaa rivit
paikallisesti. Henkilöiden nimiä ei kirjata. Tulos: hakulahteet/automaattihaku/10-swecris-<pvm>.csv.
"""
import csv, datetime, io, os, re, sys, urllib.error, urllib.parse, urllib.request
from yhteinen import EXCLUDE, FIELDS, fold, known, write, UA

API = "https://swecris-api.vr.se/v1/scp/export"
PUBLIC = ["VRSwecrisAPI2026-1", "VRSwecrisAPI2025-1", "VRSwecrisAPI2024-1"]
# Vientipääte palauttaa koko tietokannan (noin 73 000 hanketta) hakusanasta riippumatta, joten se haetaan kerran ja rajataan täällä.
SV = re.compile(r"torv|\bmyr(ar|en|ens|mark\w*)?\b|återvät|paludi|organogen|dikad|peat|\bmires?\b|\bbogs?\b|\bfens?\b|rewet|sphagnum|vitmoss|"
                r"organic soils?|kolinlagr|markkol|carbon farming|våtmarksrestaur|restaurering av våtmark|\blulucf\b", re.I)
NOT_SV = re.compile(r"\bFENS\b|återvätning efter tork|tork- och återvät|resebidrag", re.I)
csv.field_size_limit(10_000_000)


def fetch(token):
    u = API + "?" + urllib.parse.urlencode({"format": "csv"})
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Authorization": "Bearer " + token})
    with urllib.request.urlopen(req, timeout=600) as r:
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
            return fetch(t)
        except urllib.error.HTTPError as e:
            if e.code not in (401, 403):
                raise
    return None


def main():
    today = datetime.date.today().isoformat()
    data = token()
    if data is None:
        print("SweCRIS: yksikään avain ei kelpaa; aseta SWECRIS_TOKEN tai päivitä PUBLIC-lista", file=sys.stderr)
        write(f"10-swecris-{today}.csv", [])
        return
    urls, names = known()
    hits = {r.get("ProjectId"): r for r in data}
    rows = []
    for pid, r in hits.items():
        name = (r.get("ProjectTitleSv") or r.get("ProjectTitleEn") or "").strip()
        en = (r.get("ProjectTitleEn") or "").strip()
        desc = (r.get("ProjectAbstractSv") or r.get("ProjectAbstractEn") or "").strip()
        blob = " ".join([name, en, desc, r.get("ProjectAbstractEn") or ""])
        titles = f"{name} {en}"
        if not name or NOT_SV.search(titles) or EXCLUDE.search(blob):
            continue
        if not (SV.search(titles) or len({m.group(0).lower()[:5] for m in SV.finditer(blob)}) >= 3):  # otsikossa tai toistuvasti tiivistelmässä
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
            "lahde": "10", "haettu": today, "hakusana": "SweCRIS-vienti (koko tietokanta), rajaus otsikon ja tiivistelmän turve- ja suosanoilla",
            "hanke_nimi": name, "maa": "SE", "rahasto": "Kansallinen – " + funder, "alku": (r.get("ProjectStartDate") or "")[:4], "loppu": end,
            "toteuttaja": r.get("CoordinatingOrganisationNameSv") or r.get("CoordinatingOrganisationNameEn") or "",
            "kuvaus": ((f"{en}. " if en and en != name else "") + (f"Rahoitus: SEK {int(sek):,}. ".replace(",", " ") if sek else "")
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
