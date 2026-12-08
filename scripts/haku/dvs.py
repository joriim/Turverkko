"""DVS-haku (lähde 20): Saksan EIP-Agri-hanketietokanta (DVS GAP-Netzwerk), kaikki osavaltiot.

Hakusivu (TYPO3) näyttää ilman hakuehtoja kaikki hankkeet sivuittain (noin 600 hanketta, 20 sivulla).
Sivutus- ja hankelinkit sisältävät valmiin tarkisteen (cHash), joten skripti seuraa sivun omia linkkejä eikä
muodosta osoitteita itse. Jokainen hankesivu luetaan ja seulotaan kuvauksesta yhteisellä rajauksella ja
saksalaisilla suo- ja turvesanoilla. Yhteyshenkilöitä ei kirjata. Kuvaus: scripts/haku/rajapinnat/dvs.md.
Tulos: hakulahteet/automaattihaku/20-dvs-<pvm>.csv tarkistettavaksi. Ei muuta aineistoa.
"""
import datetime, html, re, sys, time, urllib.parse, urllib.request
from yhteinen import SCOPE, EXCLUDE, fold, known, write, UA

BASE = "https://www.dvs-gap-netzwerk.de"
START = BASE + "/agrar-umwelt/eip-agri/eip-projekt-datenbank/projektsuche/"
DE_SCOPE = re.compile(r"\bmoor|moore\b|moorbod|moorschutz|moorstandort|niedermoor|hochmoor|torf|anmoor|paludikult|wiedervernäss|"
                      r"vernässung|wasserstandsanhebung|organische böden|kohlenstoffreiche böden|grünland auf moor|nasswiese|"
                      r"treibhausgasemission\w* (aus|von) böden|bodenkohlenstoff|humusaufbau|carbon farming", re.I)
STATE = {"Niedersachsen und Hamburg": "DE-NI", "Schleswig-Holstein": "DE-SH"}
STATES = (r"Baden-Württemberg|Bayern|Brandenburg und Berlin|Hessen|Mecklenburg-Vorpommern|Niedersachsen und Hamburg|"
          r"Nordrhein-Westfalen|Rheinland-Pfalz|Saarland|Sachsen-Anhalt|Sachsen|Schleswig-Holstein|Thüringen")


def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            print(f"DVS {url[-60:]}: {type(e).__name__} {e}", file=sys.stderr)
            time.sleep(5)
    return ""


def text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def sections(page):
    """Hankesivun h3-otsikot ja niiden alla oleva teksti."""
    main = page[page.find("<main"):page.find("</main>")]
    title = text((re.search(r"<h2[^>]*>(.*?)</h2>", main, re.S) or [None, ""])[1])
    parts = re.split(r"<h3[^>]*>(.*?)</h3>", main, flags=re.S)
    return title, {text(parts[i]): text(parts[i + 1]) for i in range(1, len(parts) - 1, 2)}


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    details, url, pages = [], START, 0
    while url and pages < 80:
        p = get(url)
        pages += 1
        # Hakulistassa on jokaisen hankkeen osavaltio ja nimi; hankesivu avataan vain kohdealueilta tai jos nimi osuu
        for m in re.finditer(r'href="([^"]*action%5D=projektDetail[^"]*language%5D=de[^"]*)"[^>]*>(.*?)</a>', p, re.S):
            h, title = html.unescape(m.group(1)), text(m.group(2))
            h = BASE + h if h.startswith("/") else h
            before = text(p[max(0, m.start() - 800):m.start()])
            states = re.findall(STATES, before)
            state_ok = states and states[-1] in ("Niedersachsen und Hamburg", "Schleswig-Holstein")
            if h not in details and (state_ok or DE_SCOPE.search(title) or SCOPE.search(title)):
                details.append(h)
        nxt = re.search(r'title="Eine Seite weiter[^"]*"\s+href="([^"]+)"', p) or re.search(r'href="([^"]+)"[^>]*title="Eine Seite weiter', p)
        url = BASE + html.unescape(nxt.group(1)) if nxt and nxt.group(1).startswith("/") else (html.unescape(nxt.group(1)) if nxt else None)
        time.sleep(1.5)
    rows = []
    for d in details:
        p = get(d)
        time.sleep(1.5)
        if not p:
            continue
        name, sec = sections(p)
        desc = sec.get("Projektbeschreibung", "")
        blob = " ".join([name, desc, sec.get("Schlüsselwörter", "")])
        if not (DE_SCOPE.search(blob) or SCOPE.search(blob)) or EXCLUDE.search(blob):
            continue
        pid = re.search(r"projektId%5D=(\d+)", d)
        clean = START + "?" + urllib.parse.urlencode({"tx_eipagri_eipagri[action]": "projektDetail", "tx_eipagri_eipagri[projektId]": pid.group(1)}) if pid else d
        if d in urls or clean in urls or fold(name) in names:
            continue
        state = sec.get("Bundesland", "")
        members = [m.strip() for m in re.split(r";", sec.get("Mitglieder OG", "")) if m.strip()]
        budget = re.sub(r"[^\d,]", "", sec.get("Beantragtes Gesamtbudget in EUR", "")).replace(",", ".")
        rows.append(dict(
            lahde="20", haettu=today, hakusana="automaattihaku: DVS-projektihaku, kuvaus", hanke_nimi=name, lyhenne="",
            maa=STATE.get(state, "DE"), alue=state, rahasto="EIP", ohjelmakausi=sec.get("Hauptfördermittelquelle", "")[:120],
            alku=sec.get("Projektbeginn", "")[:4], loppu="", toteuttaja=members[0] if members else "", partnerit="; ".join(members[1:]),
            budjetti_eur=budget, eu_osuus_eur="", kuvaus=(desc[:1800] + f" Tila: {sec.get('Projektstatus', '')}.")[:2000],
            tuotokset="", url=d))
    rows.sort(key=lambda r: (r["alku"], r["hanke_nimi"]))
    print(f"DVS: {pages} hakusivua, {len(details)} hanketta läpikäyty, {len(rows)} uutta rajaukseen osuvaa", file=sys.stderr)
    write(f"20-dvs-{today}.csv", rows)


if __name__ == "__main__":
    main()
