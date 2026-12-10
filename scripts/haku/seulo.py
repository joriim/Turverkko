"""Automaattihaun ehdokkaiden seulonta tuontia varten.

Automaattihaut hakevat laajasti, joten ehdokkaissa on paljon vääriä osumia. Tämä skripti pitää rivit, joissa
turvemaa- tai maaperäaihe on selvästi hankkeen ydin: osuma hankkeen nimessä tai vähintään kaksi eri ydintermiä
kuvauksessa. Turpeen energiakäyttö ilman maankäyttöä jätetään pois. Hyväksytyt rivit kirjoitetaan kansioon
hakulahteet/tulokset/ ja hylätyt perusteluineen tiedostoon hakulahteet/vienti/<pvm>/seulonta_hylatyt.csv.
Seulonnan jälkeen ylläpitäjä tarkistaa hyväksytyt (kaksoisehdokkaat ja rajaus näkyvät build-ajossa).

Aja:  python scripts/haku/seulo.py hakulahteet/vienti/2026-12-08
"""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PEAT = re.compile(
    r"turve|turpee|turvem|turvep|turvetuotan|suonpohj|\bsuo\b|\bsuon\b|soiden|soilla|suometsä|suopel|rahkasammal|kosteikkoviljel|"
    r"\bpeat|peatland|\bmires?\b|\bbogs?\b|\bfens?\b|rewet|paludicult|sphagnum|raised bog|blanket bog|"
    r"\btorv|myrmark|våtmarksodling|\bmyr(ar|en|ar)?\b|"
    r"\bturba|\bturvas(e|t|est|es|el|ele|ega|mul\w*|maa\w*|väl\w*)?\b|jääksoo|kõdusoo|\bsoo(d|de|alad|alade|mets\w*|taast\w*|s|st)\b|\braba(de|s|st|mets\w*)?\b|madalsoo|"
    r"kūdr|purv|"
    r"\bmoor|moore\b|hochmoor|niedermoor|\btorf|wiedervernäss|anmoor", re.I)
SOIL = re.compile(r"organic soils?|organogenic|eloperäi|multamai|turvemai|soil organic carbon|soil carbon|maaperän hiil|hiiliviljel|carbon farming|"
                  r"humusaufbau|bodenkohlenstoff|lulucf|maankäyttösektor|mulla süsinik|augsnes ogle|organiskās augsn", re.I)
ENERGY_ONLY = re.compile(r"turpeen energiakäyt|energiaturve|turve-energia|turpeen poltto|peat (fired|power|energy)|turbakütt|katlamaja|"
                         r"kūdras izmantošan\w* enerģētik|torfkraft|harvesting and export", re.I)
NOT_PROJECT = {"30"}
# Käsin tarkistetut väärät osumat 10.12.2026 (nimen alku tai osa): tie- ja lämpöverkkohankkeet, paikannimet (Purvciems,
# Ramsi Turvas), turpeen jalostus kosmetiikaksi ja materiaaleiksi, työllisyys- ja matkailuhankkeet, yleiset tutkimusinfrat
MANUAL_EXCLUDE = [
    "Ramsi Turvas", "BIOLAN Baltic", "Ceļa posma", "Savienojošā siltumtīklu", "Rīgas Klasiskās ģimnāzijas", "Inovatīvu Baltā vītola",
    "aizvietojot esošo kūdras apkuri", "Atteikšanās no kūdras izmantošanas Preiļu", "Purvlīcis", "BioSeed Grüne Brücke", "FloraGPT",
    "NarLab", "Empowering Just and Unified", "Sekundaarsete polümeerjäätmete", "maapõueressursside", "Rääma raba ehitusgeoloogilised",
    "Mikro-mesopoorsete materjalide", "Rannikualade turbalasundites", "Turbašampooni", "aiandusturba toodete", "Uus-Kiviõli",
    "Raba päikeseelektrijaama", "T230013PKAN", "Viljakuivati jääksoojuse", "Eesti turba väärindamine", "Bioloogiline taimekaitsepreparaat",
    "aastarõngastest", "Värviliini jääksoojuse", "bioaktiivsete omaduste", "Humiinhapete eraldamine", "Turbavahapõhised", "samblike ja sammalde uuring",
    "Skuodas and Vainode", "Metal Links", "Cooperation among fire guard", "BIO+ Bioróżnorodność", "Heaths & bogs",
    "hiiltä sitovat puuntaimet", "Vihreän siirtymän edistäminen Etelä-Savon", "Siikaisten Eteläpää", "Digitaalisuuden kickstart",
    "Luovuutta rakennusalalle", "CLT-levyillä", "REMPEAT", "4T – Turpeen tilalle", "TUUMA", "Maaseutuharava", "HelpiKS", "Metsitystaito",
    "PeltoTekno", "Nurmikierron pidentäminen", "Risusuon lintutorni", "Nautatilojen kuivikehuollon", "Pieksänjärvi-Vangasjärvi", "Arvoaines",
    "keinomätäsmenetelmällä", "Vesihelmiä metsästä", "Ilmakehä- ja ympäristötutkimus infrastruktuuri", "tilastotieteen menetelmiä",
    "Hapetus-pelkistysreaktioilla", "luontokompensaatioiden kohtauspaik", "Lumen ja jään kaukokartoitus", "Yhdessä soiden",
    "hiilidioksidin talteenoton", "kasvimetaboliittien", "Nielusta päästöksi", "PERUUTETTU"]   # valtioneuvoston julkaisut: raportteja, ei hankkeita (julkaisupohjaan erikseen)


def score(row):
    name, desc = row["hanke_nimi"], row["kuvaus"] + " " + row.get("tuotokset", "")
    pn = PEAT.search(name)
    pd = {m.group(0).lower()[:6] for m in PEAT.finditer(desc)}
    sd = {m.group(0).lower()[:8] for m in SOIL.finditer(name + " " + desc)}
    if ENERGY_ONLY.search(name + " " + desc) and not re.search(r"ennallist|restor|rewet|jälkikäyt|kosteik|rekultiv|taastam|wiedervern", name + " " + desc, re.I):
        return None, "turpeen energiakäyttö ilman maankäyttöä"
    if pn or len(pd) >= 2 or (pd and sd):
        return "turvemaa", ""
    if SOIL.search(name) or len(sd) >= 2:
        return "maaperä", ""
    return None, "turvemaa- tai maaperäaihe ei ole hankkeen ydin (osumia kuvauksessa: %d)" % len(pd | sd)


def main(folder):
    folder = Path(folder)
    rejected, stats = [], []
    for f in sorted(folder.glob("*-2026-*.csv")):
        if f.name.startswith(("julkaisut", "seulonta")):
            continue
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        if not rows:
            continue
        src = rows[0]["lahde"]
        keep, seen = [], set()
        for r in rows:
            key = (r["url"] or r["hanke_nimi"]).split("/sv/")[-1] if src != "6" else (r["lyhenne"] or r["hanke_nimi"])
            if key in seen:
                continue
            seen.add(key)
            if any(x.lower() in r["hanke_nimi"].lower() for x in MANUAL_EXCLUDE):
                rejected.append({"tiedosto": f.name, "hanke_nimi": r["hanke_nimi"], "peruste": "käsin tarkistettu väärä osuma"})
                continue
            yrs = [int(x[:4]) for x in (r["alku"], r["loppu"]) if x[:4].isdigit()]
            if yrs and max(yrs) < 2014:
                rejected.append({"tiedosto": f.name, "hanke_nimi": r["hanke_nimi"], "peruste": "päättynyt ennen 2014"})
                continue
            if src in NOT_PROJECT:
                rejected.append({"tiedosto": f.name, "hanke_nimi": r["hanke_nimi"], "peruste": "julkaisu, ei hanke"})
                continue
            kind, why = score(r)
            if kind:
                keep.append(r)
            else:
                rejected.append({"tiedosto": f.name, "hanke_nimi": r["hanke_nimi"], "peruste": why})
        stats.append((f.name, len(rows), len(keep)))
        if keep:
            out = ROOT / "hakulahteet" / "tulokset" / f.name.replace(".csv", "-seulottu.csv")
            w = csv.DictWriter(open(out, "w", newline="", encoding="utf-8"), fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_NONNUMERIC)
            w.writeheader(); w.writerows(keep)
    w = csv.DictWriter(open(folder / "seulonta_hylatyt.csv", "w", newline="", encoding="utf-8"), fieldnames=["tiedosto", "hanke_nimi", "peruste"])
    w.writeheader(); w.writerows(rejected)
    for s in stats:
        print("%-36s %4d ehdokasta, %4d hyväksytty" % s)


if __name__ == "__main__":
    main(sys.argv[1])
