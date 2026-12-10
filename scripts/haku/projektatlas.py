"""Projektatlas Niedersachsen -haku (lähde 19): Ala-Saksin EU-rahoitteiset hankkeet (EFRE, ESF+, ELER).

Projektatlaksen kartta lataa kaikki hankkeet yhtenä JSON-tiedostona (sites/default/files/dd_map/geojson.json,
noin 25 000 hanketta: nimi, vuosi, summa, rahasto, tuensaaja, paikka). Nimet seulotaan saksalaisilla suo- ja
turvesanoilla ja osumien hankesivut luetaan kuvausta varten. Tuensaajista kirjataan vain organisaatiot.
Tulos: hakulahteet/automaattihaku/19-projektatlas-<pvm>.csv tarkistettavaksi.
"""
import csv, datetime, html, json, os, re, sys, time, urllib.request
from yhteinen import SCOPE, EXCLUDE, FIELDS, fold, known, write, UA

BASE = "https://projektatlas.europa-fuer-niedersachsen.de"
DE = re.compile(r"\bmoor|moore\b|moorbod|niedermoor|hochmoor|torf|anmoor|paludi|wiedervern|vernässung|wasserstandsanhebung|"
                r"organische böden|feuchtgebiet|klimaschutz durch boden|bodenschutz|bodenkohlenstoff|humus", re.I)
ORG = re.compile(r"\b(gmbh|e\.? ?v\.?|ag|kg|ggmbh|eg|mbh|stiftung|verband|universit|hochschule|landkreis|stadt|gemeinde|samtgemeinde|"
                 r"verein|institut|kammer|amt|land niedersachsen|zweckverband|genossenschaft|nlwkn|gbr|ug|zentrum|kreis|forst|"
                 r"wasser|unterhaltungsverband|naturschutz|bund|nabu)\b", re.I)
FOND = {"38": "ESF", "39": "EFRE", "40": "ELER"}


def page(slug):
    for path in (f"/de/projekte/{slug}", f"/de/foerderprojekte/{slug}", f"/projekte/{slug}"):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": UA}), timeout=40) as r:
                return BASE + path, r.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            continue
    return "", ""


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", s, flags=re.S))).strip()


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    with urllib.request.urlopen(urllib.request.Request(BASE + "/sites/default/files/dd_map/geojson.json", headers={"User-Agent": UA}), timeout=180) as r:
        items = json.loads(r.read())
    print(f"Projektatlas: {len(items)} hanketta", file=sys.stderr)
    rows = []
    for p in items:
        t = p.get("title", "")
        if not (DE.search(t) or SCOPE.search(t)) or EXCLUDE.search(t) or fold(t) in names:
            continue
        url, body = page(p.get("url", ""))
        time.sleep(1)
        main_txt = text(body[body.find("<main"):body.find("</main>")]) if body else ""
        sponsor = p.get("sponsor", "")
        rows.append({
            "lahde": "19", "haettu": today, "hakusana": "Projektatlas Niedersachsen (kaikki hankkeet JSON), seulonta nimestä suo- ja maaperäsanoilla",
            "hanke_nimi": t, "maa": "DE", "alue": f"Niedersachsen, {p.get('location', '')}".strip(", "),
            "rahasto": FOND.get(str(p.get("fond")), str(p.get("fond", ""))), "alku": p.get("date", ""),
            "toteuttaja": sponsor if ORG.search(sponsor) else "",
            "budjetti_eur": str(round(float(p["amount"]))) if p.get("amount") not in (None, "", "0.00") else "",
            "kuvaus": main_txt[:1500], "url": url or BASE + "/",
        })
    print(f"Projektatlas: {len(rows)} ehdokasta", file=sys.stderr)
    write(f"19-projektatlas-{today}.csv", rows)
    if os.environ.get("TULOSTA_CSV"):
        w = csv.DictWriter(sys.stdout, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
