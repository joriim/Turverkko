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
ORG = re.compile(r"\b(gmbh|e\.? ?v\.?|ag|kg|ggmbh|eg|mbh|aör|a\.ö\.r\.|gbr|ug)\b|universit|hochschule|landkreis|\bstadt\b|gemeinde|stiftung|"
                 r"verband|verein|institut|kammer|\bamt\b|landesamt|verwaltung|\bland niedersachsen|genossenschaft|nlwkn|zentrum|"
                 r"forst|naturschutz|\bnabu\b|\bbund\b|\bregion\b|naturpark|schutzstation|klosterflecken|\barl\b", re.I)
PERSON = re.compile(r"inhaber", re.I)  # yksityisten elinkeinonharjoittajien nimiä ei kirjata


def is_org(name):
    name = re.sub(r"\s+Weitere Projektträger.*", "", name or "").strip()
    return name if name and ORG.search(name) and not PERSON.search(name) else ""


FOND = {"5": "EFRE", "6": "ELER", "33": "Interreg", "38": "ESF"}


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


CATS = (r"(?:Bauen und Infrastruktur|Daseinsvorsorge|Governance|Handwerk|Innovation|Land- und Forstwirtschaft|Mobilität|"
        r"Regionalentwicklung|Soziales, Bildung und Gleichstellung|Tourismus|Umwelt, Natur und Klimaschutz|Forschung|Wirtschaft|"
        r"Energie|Digitalisierung|Bildung|Arbeit|Beschäftigung|Kultur|Grenzüberschreitende Zusammenarbeit)")


def parse(t, title):
    """Hankesivun tekstistä kuvaus, toteuttaja, aikaväli, rahasto ja summat."""
    out = {}
    body = t.split(title, 2)[-1] if t.count(title) >= 2 else t
    body = re.sub(r"^\s*(?:" + CATS + r"\s*)+", "", body.strip())
    m = re.match(r"(.*?)\s+Projektstandort\b", body, re.S)
    out["kuvaus"] = (m.group(1) if m else "").strip()
    m = re.search(r"Projektträger\s+(.*?)\s+Förderzeitraum", t)
    out["traeger"] = m.group(1).strip() if m else ""
    m = re.search(r"Förderzeitraum\s+\d\d\.\d\d\.(\d{4})\s*-\s*\d\d\.\d\d\.(\d{4})", t)
    if m:
        out["alku"], out["loppu"] = m.groups()
    m = re.search(r"Fonds Dies ist der EU-Fonds.*?stammen\.\s+(\S.*?)\s+Summe", t)
    out["fonds"] = m.group(1).strip() if m else ""
    for key, rx in (("eu", r"Summe EU-Förderung.*?Genannten\.\s+([\d.]+)"), ("gesamt", r"Förderfähige Gesamtausgaben.*?Genannten\s+([\d.]+)")):
        m = re.search(rx, t)
        out[key] = m.group(1).replace(".", "") if m else ""
    m = re.search(r"Förderangebot\s+(.*?)\s+Weitere Infos", t)
    out["angebot"] = m.group(1).strip() if m else ""
    return out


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
        info = parse(main_txt, t) if main_txt else {}
        sponsor = is_org(info.get("traeger") or p.get("sponsor", ""))
        prev = next((r for r in rows if r["hanke_nimi"] == t), None)
        if prev:  # Interreg-hankkeet ovat atlaksessa kerran jokaista niedersachsenilaista partneria kohden
            if sponsor and sponsor != prev["toteuttaja"] and sponsor not in prev["partnerit"]:
                prev["partnerit"] = "; ".join(x for x in (prev["partnerit"], sponsor) if x)
            continue
        fund = info.get("fonds") or FOND.get(str(p.get("fond")), "")
        rows.append({
            "lahde": "19", "haettu": today, "hakusana": "Projektatlas Niedersachsen (kaikki hankkeet JSON), seulonta nimestä suo- ja maaperäsanoilla",
            "hanke_nimi": t, "maa": "DE-NI", "alue": f"Niedersachsen, {p.get('location', '')}".strip(", "),
            "rahasto": fund + (f" – {info['angebot']}" if info.get("angebot") else ""),
            "alku": info.get("alku") or p.get("date", ""), "loppu": info.get("loppu", ""),
            "toteuttaja": sponsor, "partnerit": "",
            "budjetti_eur": info.get("gesamt") or (str(round(float(p["amount"]))) if p.get("amount") not in (None, "", "0.00") else ""),
            "eu_osuus_eur": info.get("eu", ""), "kuvaus": (info.get("kuvaus") or "")[:1500], "url": url or BASE + "/",
        })
    print(f"Projektatlas: {len(rows)} ehdokasta", file=sys.stderr)
    write(f"19-projektatlas-{today}.csv", rows)
    if os.environ.get("TULOSTA_CSV"):
        w = csv.DictWriter(sys.stdout, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
