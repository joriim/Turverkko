"""EU CAP Network -haku (lähde 2): EIP-AGRI-hanketietokanta (toimintaryhmät, Horizon-monitoimijahankkeet, muut innovaatiohankkeet).

Tietokannan hakuparametrit eivät toimi palvelinhaussa, mutta koko listaus on sivutettuna osoitteessa
/projects/search_en?page=N (10 hanketta sivulla, noin 620 sivua). Skripti käy listauksen läpi, seuloo otsikot
turve- ja suosanoilla ja lukee osumien hankesivut. Mukaan otetaan hankkeet, joiden sivulla mainitaan rajauksen maa
tai alue. Kattaa myös Irlannin EIP-toimintaryhmät (lähde 16). Tulos: hakulahteet/automaattihaku/2-cap-<pvm>.csv.
"""
import csv, datetime, html, os, re, sys, time, urllib.request
from yhteinen import EXCLUDE, FIELDS, fold, known, write

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
BASE = "https://eu-cap-network.ec.europa.eu"
PEAT = re.compile(r"peat|\bbogs?\b|\bfens?\b|\bmires?\b|rewet|re-wet|paludi|sphagnum|organic soils?|carbon[- ]rich soils?|carbon farming|"
                  r"turve|turpe|suomets|\bsuo\b|torv|\bmyr\b|våtmark|\bmoor|torf|turba|turvas|\bsoo\b|kūdr|purv|wetland", re.I)
COUNTRY = [("Finland", "FI"), ("Sweden", "SE"), ("Estonia", "EE"), ("Latvia", "LV"), ("Ireland", "IE"), ("Niedersachsen", "DE-NI"),
           ("Lower Saxony", "DE-NI")]
SKIP = re.compile(r"^/projects/(practice-abstracts|search|about|operational-groups|horizon)", re.I)


def get(u, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "en"}), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(10)


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", s, flags=re.S))).strip()


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    items, page, empty = {}, 0, 0
    limit = int(os.environ.get("CAP_SIVUT", "900"))
    while page < limit and empty < 4:
        try:
            b = get(f"{BASE}/projects/search_en?page={page}")
        except Exception as e:  # noqa: BLE001
            print(f"CAP sivu {page}: {e}", file=sys.stderr); empty += 1; page += 1; continue
        new = 0
        for href, inner in re.findall(r'<a[^>]+href="(/projects/[^"?#]+_en)"[^>]*>(.*?)</a>', b, re.S):
            t = text(inner)
            if SKIP.match(href) or len(t) < 6 or href in items:
                continue
            items[href] = t; new += 1
        if not new:
            empty += 1
            print(f"CAP sivu {page}: ei uusia hankkeita ({len(b)} merkkiä): {text(b)[:160]}", file=sys.stderr)
            time.sleep(90)   # palvelin rajoittaa tiheitä pyyntöjä: odota ja yritä samaa sivua uudelleen
            if empty < 3:
                continue
        else:
            empty = 0
        page += 1
        time.sleep(3)
    print(f"CAP: {page} sivua, {len(items)} hanketta", file=sys.stderr)
    rows = []
    for href, title in items.items():
        if not PEAT.search(title) or EXCLUDE.search(title):
            continue
        url = BASE + href
        if url in urls or fold(title) in names:
            continue
        try:
            d = get(url)
        except Exception as e:  # noqa: BLE001
            print(f"CAP {href}: {e}", file=sys.stderr); continue
        time.sleep(1)
        i = d.find("<main")
        t = text(d[i:] if i >= 0 else d)
        cc = next((c for n, c in COUNTRY if re.search(r"\b" + n + r"\b", t)), None)
        if os.environ.get("TULOSTA_CSV"):
            print(f"CAP osuma [{cc}] {title[:90]} :: {t[:700]}", file=sys.stderr)
        if not cc:
            continue
        m = re.search(r"Project(?: period)?\s*(\d{4})\s*[-–]\s*(\d{4})", t) or re.search(r"\b(20[12]\d)\s*[-–]\s*(20[123]\d)\b", t)
        coord = re.search(r"(?:Project coordinator|Coordinator|Main funding source[^A-Z]*)\s+([A-ZÅÄÖ][^.|]{3,90}?)\s+(?:Project partners?|Contact|Location|Address|E-mail)", t)
        kind = "Horizon" if re.search(r"Horizon (2020|Europe)", t[:1500]) else "EIP"
        rows.append({
            "lahde": "2", "haettu": today, "hakusana": "EU CAP Network: koko hankelistaus sivuittain, otsikon seulonta",
            "hanke_nimi": title, "maa": cc, "rahasto": kind, "alku": m.group(1) if m else "", "loppu": m.group(2) if m else "",
            "toteuttaja": coord.group(1).strip() if coord else "", "kuvaus": t[:1700], "url": url,
        })
    print(f"CAP: {len(rows)} ehdokasta", file=sys.stderr)
    write(f"2-cap-{today}.csv", rows)
    if os.environ.get("TULOSTA_CSV"):
        w = csv.DictWriter(sys.stdout, fieldnames=FIELDS); w.writeheader(); w.writerows({k: r.get(k, "") for k in FIELDS} for r in rows)


if __name__ == "__main__":
    main()
