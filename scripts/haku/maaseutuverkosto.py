"""Maaseuturahaston hankerekisteri (lähde 6): kaikki EU:n maaseuturahoitusta saaneet hankkeet, Leader mukaan lukien.

Rekisteri on siirtynyt osoitteeseen maaseutuverkosto.fi/hankkeet (Ruokaviraston tiedot, päivittyy vuorokausittain).
Rajapinta selvitettiin 8.12.2026 (scripts/haku/rajapinnat/maaseutuverkosto.md): WordPressin avoin REST-rajapinta
/wp-json/wp/v2/projects?search=<sana> palauttaa hankkeet kenttineen (acf: hakija, kuvaus, rahoitus, päivämäärät, Leader-ryhmä).
Yritystuet (hakemustyyppi Yritystuki) jätetään pois rajauksen mukaisesti. Osumat seulotaan nimestä ja kuvauksesta.
Tulos: hakulahteet/automaattihaku/6-maaseutu-<pvm>.csv tarkistettavaksi. Ei muuta aineistoa.
"""
import datetime, html, json, re, sys, time, urllib.parse, urllib.request
from yhteinen import SCOPE, EXCLUDE, fold, known, write, UA

API = "https://maaseutuverkosto.fi/wp-json/wp/v2/projects"
TERMS = ["turve", "turvetuotanto", "turvemaa", "turvepelto", "suo", "suometsä", "suopelto", "ennallistaminen", "kosteikko",
         "kosteikkoviljely", "rahkasammal", "suometsien", "säätösalaojitus", "hiilensidonta",
         "hiiliviljely", "maaperän hiili", "ilmastoviisas", "eloperäinen", "torv", "våtmark"]
FIELDS = "id,link,title,acf"
# Pelkkä kosteikko, vesienhoito tai ennallistaminen ei riitä (vesistökunnostukset, hyljekorvaukset): vaaditaan turve-, suo- tai maaperäsana
PEAT = re.compile(r"turve|turpee|turvem|turvep|\bsuo|suon\b|soiden|soilla|soide|suometsä|suopel|rahkasammal|kosteikkoviljel|paludikult|"
                  r"maaperän hiil|hiiliviljel|eloperäi|multamai|torv|myrmark|våtmarksodling", re.I)


def get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"}), timeout=90) as r:
                return json.loads(r.read()), int(r.headers.get("X-WP-TotalPages") or 1)
        except Exception as e:  # noqa: BLE001
            print(f"maaseutuverkosto {params}: {type(e).__name__} {e}", file=sys.stderr)
            time.sleep(15 * (i + 1))
    return [], 0


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    found = {}
    for term in TERMS:
        page, pages = 1, 1
        while page <= pages and page <= 50:
            items, pages = get({"search": term, "per_page": 100, "page": page, "_fields": FIELDS})
            for it in items:
                found.setdefault(it["id"], (it, set()))[1].add(term)
            page += 1
            time.sleep(1.5)
    rows = []
    for pid, (it, terms) in found.items():
        a = it.get("acf") or {}
        if (a.get("hakemustyyppiFi") or "").lower().startswith("yritystuki"):
            continue
        name = html.unescape((it.get("title") or {}).get("rendered", "")).strip()
        desc = " ".join(x for x in [a.get("julkinenKuvaus"), a.get("yhteenvetohankkeesta"), a.get("tiivistelmaenglanniksi"), a.get("tulokset")] if x)
        desc = re.sub(r"<[^>]+>", " ", desc)
        if not (SCOPE.search(name + " " + desc) and PEAT.search(name + " " + desc)) or EXCLUDE.search(name + " " + desc):
            continue
        url = (it.get("link") or "").replace("/sv/projekt/", "/hankkeet/")
        if url in urls or fold(name) in names:
            continue
        leader = a.get("leaderryhmaFi") if a.get("leader") else ""
        rows.append(dict(
            lahde="6", haettu=today, hakusana="; ".join(sorted(terms)), hanke_nimi=name, lyhenne=a.get("hankenumero") or "", maa="FI",
            alue=(a.get("toteutuskuntaFi") or "").title() or (a.get("elykeskusFi") or ""), rahasto="Leader" if leader else "MSR",
            ohjelmakausi=a.get("ohjelmaFi") or "", alku=(a.get("aloituspvm") or "")[:10], loppu=(a.get("lopetuspvm") or "")[:10],
            toteuttaja=a.get("hakijannimi") or "", partnerit="", budjetti_eur=a.get("kokonaisrahoitus") or "", eu_osuus_eur=a.get("euOsuus") or "",
            kuvaus=(desc[:1700] + f" {a.get('hakemustyyppiFi', '')}; {a.get('toimenpideFi', '')}" + (f"; Leader-ryhmä {leader}" if leader else "")
                    + f"; rahoittaja {a.get('elykeskusFi', '')}.")[:2000],
            tuotokset=re.sub(r"<[^>]+>", " ", a.get("tulokset") or "")[:1000], url=url))
    rows.sort(key=lambda r: (r["alku"], r["hanke_nimi"]))
    print(f"Maaseutuverkosto: {len(found)} osumaa, {len(rows)} uutta rajaukseen osuvaa", file=sys.stderr)
    write(f"6-maaseutu-{today}.csv", rows)


if __name__ == "__main__":
    main()
