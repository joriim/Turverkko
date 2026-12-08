"""ESfondi-haku (lähde 14): Latvian EU-rahastojen toteutetut hankkeet, kaudet 2014–2020 ja 2021–2027.

Rajapinta selvitettiin hakusivun verkkoliikenteestä 7.12.2026: sivu hakee tulokset JSON-muodossa osoitteesta
/api/implemented-projects/<kokoelma>/search (Statamic, ei avainta, 25 hanketta sivulla). Ilman hakuehtoja
rajapinta palauttaa kaikki hankkeet kuvauksineen (kopsavilkums), joten skripti käy koko luettelon läpi ja
seuloo nimen, kuvauksen ja kohderyhmän latvialaisilla turve- ja suosanoilla sekä yhteisellä rajauksella.
Selaimen haku etsii vain hankkeen nimestä. Kuvaus: scripts/haku/rajapinnat/esfondi.md.
Tulos: hakulahteet/automaattihaku/14-esfondi-<pvm>.csv tarkistettavaksi. Ei muuta aineistoa.
"""
import datetime, json, re, sys, time, urllib.request
from yhteinen import SCOPE, EXCLUDE, fold, known, write, UA

BASE = "https://www.esfondi.lv"
COLLECTIONS = {"implemented_projects_2021-2027": "2021-2027", "implemented_projects": "2014-2020"}
# Rajattu tiukasti: ilmastotavoitteet (siltumnīcefekta gāzes) ja degradētas teritorijas osuvat lähes jokaiseen
# kaupunki- ja infrahankkeeseen, joten ne eivät yksin riitä
LV_SCOPE = re.compile(r"kūdr|purv|mitrāj|paludikult|organisk\w* augsn|meliorāc|\bzizimm|augsnes ogle|renaturaliz|"
                      r"rekultivāc\w* (kūdr|purv)|kūdras ieguves viet", re.I)
# Väärät osumat: turpeen energiakäyttö ilman maankäyttöä, katuvalaistus, yleiset energiaremontit
LV_EXCLUDE = re.compile(r"energoefektivit|siltumapgād(?!.*rekultiv)|apkures|katlumāj|ielu apgaismojum|daudzdzīvokļu|"
                        r"ražošanas ēk|rūpniecisk\w* (teritorij|zon)|transportlīdzek|elektroautobus|ceļa pārbūv", re.I)
FUND = {"TPF": "JTF", "ERAF": "EAKR", "KF": "KF", "ESF": "ESR+", "ESF+": "ESR+"}


def page(coll, n):
    url = f"{BASE}/api/implemented-projects/{coll}/search?page={n}&site=lv&max_depth=1"
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"}), timeout=90) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            print(f"ESfondi {coll} sivu {n}: {type(e).__name__} {e}", file=sys.stderr)
            time.sleep(60 * (i + 1))   # palvelin hylkää yhteyksiä, jos pyyntöjä tulee tiheään
    return None


def s(v):
    return str(v if v is not None else "").strip()


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    rows, seen, total = [], set(), 0
    for coll, period in COLLECTIONS.items():
        n, last = 1, 1
        while n <= last:
            d = page(coll, n)
            if not d:
                break
            last = d["meta"]["last_page"]
            for p in d["data"]:
                total += 1
                name = s(p.get("projektanosaukums")) or s(p.get("title"))
                blob = " ".join([name, s(p.get("kopsavilkums")), s(p.get("merkagrupa"))])
                if not (LV_SCOPE.search(blob) or SCOPE.search(blob)) or EXCLUDE.search(blob) or LV_EXCLUDE.search(blob) and not re.search(r"kūdr|purv", name, re.I):
                    continue
                url = BASE + s(p.get("url"))
                if url in urls or fold(name) in names or url in seen:
                    continue
                seen.add(url)
                partners = s(p.get("sadarbibaspartneranosaukums"))
                rows.append(dict(
                    lahde="14", haettu=today, hakusana="automaattihaku: ESfondi-rajapinta, nimi ja kuvaus", hanke_nimi=name,
                    lyhenne=s(p.get("projektanumurs")), maa="LV", alue=s(p.get("istenosanasvietasregions")),
                    rahasto=FUND.get(s(p.get("esfonds")), ""), ohjelmakausi=period, alku=s(p.get("sakumadatums"))[:10],
                    loppu=s(p.get("beigudatums"))[:10], toteuttaja=s(p.get("iesniedzejanosaukums")), partnerit=partners.replace(",", ";") if partners else "",
                    budjetti_eur=s(p.get("kopejaisfinansejums")), eu_osuus_eur=s(p.get("esfondulidzfinansejums")),
                    kuvaus=(s(p.get("kopsavilkums"))[:1800] + f" SAM {s(p.get('samnumurs'))}; tila {s(p.get('projektastatuss'))}.")[:2000],
                    tuotokset="", url=url))
            n += 1
            time.sleep(4)
    rows.sort(key=lambda r: (r["alku"], r["hanke_nimi"]))
    print(f"ESfondi: {total} hanketta läpikäyty, {len(rows)} uutta rajaukseen osuvaa", file=sys.stderr)
    write(f"14-esfondi-{today}.csv", rows)


if __name__ == "__main__":
    main()
