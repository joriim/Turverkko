"""LIFE-haku (lähde 3): LIFE-ohjelman hankkeet LIFE Public Databasesta.

Rajapinta selvitettiin hakusivun omasta koodista 8.12.2026 (scripts/haku/rajapinnat/README.md):
- POST https://webgate.ec.europa.eu/life/publicWebsite/api/rest/dissemination/search (lomakemuotoinen runko,
  basicSearchText ja page), 10 hanketta sivulla, vastauksessa total,
- hankesivu (projectPublicPageFriendlyUrl) on palvelimella muodostettu HTML: kuvaus, ADMINISTRATIVE DATA
  (alku, loppu, budjetti, EU-osuus) ja koordinoiva tuensaaja. Yhteyshenkilöä ei kirjata.
Hankkeen maa luetaan viitteestä (esim. LIFE22-NAT-NL-…, LIFE19 NAT/FR/000258). Mukaan Suomi, Ruotsi, Viro, Latvia,
Irlanti ja Saksa.

LIFE-palvelin katkaisee GitHubin palvelimien yhteydet ja palauttaa niille virheen 500 (koeajo 8.12.2026), joten tämä ajetaan omalla ajokoneella
(.github/workflows/automaattihaku-oma-kone.yml).
Tulos: hakulahteet/automaattihaku/3-life-<pvm>.csv tarkistettavaksi. Ei muuta aineistoa.
"""
import datetime, html, json, re, sys, time, urllib.parse, urllib.request
from yhteinen import SCOPE, EXCLUDE, fold, known, write, UA

BASE = "https://webgate.ec.europa.eu"
SEARCH = BASE + "/life/publicWebsite/api/rest/dissemination/search"
TERMS = ["peatland", "peat", "mire", "bog", "fen", "rewetting", "paludiculture", "organic soil", "raised bog", "wetland restoration"]
SCOPE_CC = {"FI": "FI", "SE": "SE", "EE": "EE", "LV": "LV", "IE": "IE", "DE": "DE"}
EMPTY = dict(freeTextSearchType="0", years="", priorityAreas="", submittingCountries="", benefitingCountries="", nutsCodes="",
             beneficiaryTypes="", themes="", keywords="", legislatives="", habitats="", species="", redSpecies="", nat2kSites="", cache="false")


def post(term, page):
    body = urllib.parse.urlencode({**EMPTY, "basicSearchText": term, "page": str(page)}).encode()
    req = urllib.request.Request(SEARCH, data=body, headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                                                            "X-Requested-With": "XMLHttpRequest", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read())


def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            if i == 2:
                raise
            time.sleep(20 * (i + 1))


def country(ref):
    m = re.search(r"LIFE\d{2}[- ]\w+[-/]([A-Z]{2})[-/]", ref or "")
    return m.group(1) if m else ""


def field(text, label):
    m = re.search(label + r":\s*([^\n]+)", text)
    return m.group(1).strip() if m else ""


def eur(v):
    return re.sub(r"[^\d.]", "", v.replace(",", ""))


def dmy(v):
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", v)
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else v


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    hits = {}
    for term in TERMS:
        page, total = 1, 1
        while (page - 1) * 10 < total and page <= 60:
            try:
                d = post(term, page)
            except Exception as e:  # noqa: BLE001
                print(f"LIFE {term} sivu {page}: {type(e).__name__} {e}", file=sys.stderr)
                break
            total = d.get("total") or 0
            for p in d.get("data", []):
                if SCOPE_CC.get(country(p.get("reference"))):
                    hits.setdefault(p["projectId"], (p, set()))[1].add(term)
            page += 1
            time.sleep(3)
    rows = []
    for pid, (p, terms) in hits.items():
        url = BASE + p["projectPublicPageFriendlyUrl"]
        if url in urls or fold(p.get("title") or "") in names or fold(p.get("acronym") or "-") in names:
            continue
        try:
            page = get(url)
        except Exception as e:  # noqa: BLE001
            print(f"LIFE {url}: {type(e).__name__} {e}", file=sys.stderr)
            continue
        time.sleep(3)
        text = html.unescape(re.sub(r"<[^>]+>", "\n", re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S)))
        text = re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", text))
        a, b = text.find("PROJECT DESCRIPTION"), text.find("ADMINISTRATIVE DATA")
        desc = re.sub(r"\s+", " ", text[a + 19:b] if a >= 0 and b > a else "").strip()
        if not SCOPE.search((p.get("title") or "") + " " + desc) or EXCLUDE.search((p.get("title") or "") + " " + desc):
            continue
        cc = SCOPE_CC[country(p["reference"])]
        rows.append(dict(
            lahde="3", haettu=today, hakusana="; ".join(sorted(terms)), hanke_nimi=(p.get("title") or "").strip(), lyhenne=(p.get("acronym") or "").strip(),
            maa=cc, alue="", rahasto="LIFE", ohjelmakausi="2021-2027" if (p.get("year") or 0) >= 2021 else "2014-2020",
            alku=dmy(field(text, "Start Date")), loppu=dmy(field(text, "End Date")), toteuttaja=field(text, "Coordinating Beneficiary"), partnerit="",
            budjetti_eur=eur(field(text, "Total Eligible Budget") or field(text, "Total budget")), eu_osuus_eur=eur(field(text, "EU Contribution")),
            kuvaus=(desc[:1800] + f" Viite {p.get('reference', '')}.")[:2000], tuotokset="", url=url))
    rows.sort(key=lambda r: (r["alku"], r["hanke_nimi"]))
    print(f"LIFE: {len(hits)} osumaa kohdemaista, {len(rows)} uutta rajaukseen osuvaa", file=sys.stderr)
    write(f"3-life-{today}.csv", rows)


if __name__ == "__main__":
    main()
