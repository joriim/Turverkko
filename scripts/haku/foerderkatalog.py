"""Förderkatalog-haku (lähde 21): Saksan liittovaltion hankerahoitus (BMFTR, BMLEH, BMUKN ym.).

Pikahaku hakee teema-, tunnus- ja toteuttajakentistä; jokerimerkki % on pakollinen (esim. %Moor%). Tuloslistan
saa kokonaisena CSV-vientinä (actionMode=print&presentationType=csv) samassa istunnossa. Rivit seulotaan
suo- ja turvesanoilla, ja mukaan otetaan Ala-Saksin ja Schleswig-Holsteinin osahankkeet. Saman yhteishankkeen
(Verbundprojekt) osahankkeet yhdistetään yhdeksi riviksi. Tulos: hakulahteet/automaattihaku/21-foerderkatalog-<pvm>.csv.
"""
import csv, datetime, html, http.cookiejar, io, os, re, sys, time, urllib.parse, urllib.request
from yhteinen import SCOPE, EXCLUDE, FIELDS, fold, known, write, UA

BASE = "https://foerderportal.bund.de"
F = BASE + "/foekat/jsp/"
TERMS = ["%Moor%", "%Torf%", "%Paludi%", "%vernäss%", "%vernaess%", "%organische Böden%", "%Torfmoos%", "%Sphagnum%", "%peatland%"]
DE = re.compile(r"\bmoor(e|en|es|s)?\b|moor\w*(schutz|bod|böd|nutz|vernäss|renatur|entwickl|kund|standort|klima|erhalt|regener|"
                r"manag|bewirtschaft|landwirt|forsch|wasser|ökolog|emission|biomass|pflanz)|niedermoor|hochmoor|\btorf|paludi|wiedervern|"
                r"organische[nr]? böden|organic soils?|peat|sphagnum|nasswiese|wasserstandsanhebung", re.I)
NOT_DE = re.compile(r"^(KSI|NKI: (Klimaschutz|Erstellung|Energie|Sanierung|Radverkehr)|Ladeinfrastruktur|E-Mobilität)|"
                    r"straße|weg\b|radweg|beleuchtung|schule|kita|im moore \d|moorgärten|moorhus|moordorf|moormerland|moorrege|"
                    r"königsmoor|bleckeder moor|sielbecker moor|hemmoor", re.I)
PRIVATE = re.compile(r"keine anzeige|datenschutz", re.I)
STATES = {"Niedersachsen": "DE-NI", "Schleswig-Holstein": "DE-SH"}


def session():
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    op.addheaders = [("User-Agent", UA)]
    return op


def search(term):
    op = session()
    mask = op.open(F + "SucheAction.do?actionMode=searchmask", timeout=60).read().decode("latin-1")
    act = re.search(r'id="searchForm"[^>]*action="([^"]+)"', mask).group(1)
    data = urllib.parse.urlencode({"suche.detailSuche": "false", "suche.schnellSuche": term, "submitAction": "Schnellsuche starten"},
                                  encoding="iso-8859-15").encode()
    op.open(urllib.request.Request(BASE + act + "?actionMode=searchlist", data=data), timeout=90).read()
    raw = op.open(F + "SucheAction.do?actionMode=print&presentationType=csv", timeout=120).read()
    text = raw.decode("utf-8-sig", "replace") if raw[:3] == b"\xef\xbb\xbf" else raw.decode("cp1252", "replace")
    rows = list(csv.reader(io.StringIO(text), delimiter=";"))
    clean = [[re.sub(r'^="?|"$', "", c).strip() for c in r] for r in rows if r]
    if not clean:
        return []
    head = clean[0]
    return [dict(zip(head, r)) for r in clean[1:]] if head and head[0] == "FKZ" else []


def col(r, *names):
    for n in names:
        for k, v in r.items():
            if k.startswith(n) and v:
                return v
    return ""


def year(s):
    m = re.search(r"(\d{4})", s or "")
    return m.group(1) if m else ""


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    hits = {}
    for t in TERMS:
        try:
            rs = search(t)
        except Exception as e:  # noqa: BLE001
            print(f"Förderkatalog {t}: {type(e).__name__} {e}", file=sys.stderr); rs = []
        print(f"Förderkatalog {t}: {len(rs)} riviä", file=sys.stderr)
        for r in rs:
            hits.setdefault(r.get("FKZ"), r)
        time.sleep(2)
    if hits:
        print("Sarakkeet:", list(next(iter(hits.values())).keys()), file=sys.stderr)
    groups = {}
    for fkz, r in hits.items():
        theme = col(r, "Thema")
        if not (DE.search(theme) or SCOPE.search(theme)) or NOT_DE.search(theme) or EXCLUDE.search(theme):
            continue
        if year(col(r, "Laufzeit bis")) and year(col(r, "Laufzeit bis")) < "2014":
            continue
        states = {col(r, "Bundesland")} | {v for k, v in r.items() if k.startswith("Bundesland")}
        region = next((STATES[s] for s in states if s in STATES), None)
        name = re.split(r";\s*Teil(?:vorhaben|projekt)|\s+-\s+Teilprojekt|,\s*Teilprojekt|\s*-\s*TP\s*\d", theme)[0].strip()
        name = re.sub(r"^Verbundprojekt:?\s*", "", name)
        key = fold(name)
        g = groups.setdefault(key, {"name": name, "rows": [], "regions": set()})
        g["rows"].append(r)
        if region:
            g["regions"].add(region)
    out = []
    for g in groups.values():
        if not g["regions"] or fold(g["name"]) in names:
            continue
        rs = g["rows"]
        orgs = list(dict.fromkeys(col(r, "Förderempfänger") for r in rs if col(r, "Förderempfänger") and not PRIVATE.search(col(r, "Förderempfänger"))))
        total = 0.0
        for r in rs:
            try:
                total += float(re.sub(r"[^\d,]", "", col(r, "Förder- /")).replace(",", ".") or 0)
            except ValueError:
                pass
        starts = [year(col(r, "Laufzeit von", "Laufzeit")) for r in rs]
        ends = [year(col(r, "Laufzeit bis")) for r in rs]
        fkz = [r.get("FKZ") for r in rs]
        out.append({
            "lahde": "21", "haettu": today, "hakusana": "Förderkatalog pikahaku: " + ", ".join(TERMS),
            "hanke_nimi": g["name"], "maa": sorted(g["regions"])[0], "alue": ", ".join(sorted({col(r, "Bundesland") for r in rs} - {""})),
            "rahasto": "Kansallinen (liittovaltio) – " + ", ".join(sorted({col(r, "Ressort") for r in rs} - {""})),
            "alku": min([s for s in starts if s] or [""]), "loppu": max([e for e in ends if e] or [""]),
            "toteuttaja": orgs[0] if orgs else "", "partnerit": "; ".join(orgs[1:]),
            "budjetti_eur": str(round(total)) if total else "",
            "kuvaus": "Liittovaltion rahoitus (osuus) yhteensä. Osahankkeet (FKZ): " + ", ".join(fkz) + ". " +
                      " | ".join(dict.fromkeys(col(r, "Thema") for r in rs))[:1200],
            "url": F + "SucheAction.do?actionMode=view&fkz=" + urllib.parse.quote(fkz[0]),
        })
    print(f"Förderkatalog: {len(out)} ehdokasta (NI/SH)", file=sys.stderr)
    write(f"21-foerderkatalog-{today}.csv", out)
    if os.environ.get("TULOSTA_CSV"):
        w = csv.DictWriter(sys.stdout, fieldnames=FIELDS); w.writeheader(); w.writerows(out)


if __name__ == "__main__":
    main()
