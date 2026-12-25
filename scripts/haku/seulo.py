"""Automaattihaun ehdokkaiden seulonta.

Automaattihaut hakevat laajasti, joten ehdokkaissa on paljon vääriä osumia. Tämä skripti pitää rivit, joissa
turvemaa- tai maaperäaihe on selvästi hankkeen ydin: osuma hankkeen nimessä tai vähintään kaksi eri ydintermiä
kuvauksessa. Turpeen energiakäyttö ilman maankäyttöä, ennen vuotta 2014 päättyneet hankkeet ja julkaisut jäävät pois.

  python scripts/haku/seulo.py [kansio]            yhteenveto: kansio/ehdokkaat.md (oletuskansio hakulahteet/automaattihaku)
  python scripts/haku/seulo.py [kansio] --kirjaa   lisäksi: hylätyt muistiin tiedostoon automaattihaku/kasitellyt.csv ja
                                                   ehdokastiedostoihin jäävät vain seulan läpäisseet rivit
  python scripts/haku/seulo.py [kansio] --tuo      lisäksi: läpäisseet rivit kansioon hakulahteet/tulokset/ (*-seulottu.csv)

Viikkoajo käyttää valintaa --kirjaa, joten samaa hylättyä ehdokasta ei ehdoteta uudelleen. Käsin hylätty ehdokas
lisätään samaan tiedostoon (paatos = hylätty käsin). Rivin poistaminen tiedostosta palauttaa ehdokkaan seuraavaan ajoon.
"""
import csv, datetime, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yhteinen import FIELDS, KASITELLYT, KASITELLYT_FIELDS, OUT, fold, kasitellyt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PEAT = re.compile(
    r"turve|turpee|turvem|turvep|turvetuotan|suonpohj|\bsuo\b|\bsuon\b|soiden|soilla|soihin|soista|soille|\bsoita\b|suomets|suopel|suoluon|rahkasammal|kosteikkoviljel|kosteikkomets|"
    r"\bpeat|peatland|\bmires?\b|\bbogs?\b|\bfens?\b|rewet|paludicult|sphagnum|raised bog|blanket bog|"
    r"\btorv|myrmark|våtmarksodling|\bmyr(ar|en|ar)?\b|"
    r"\bturba|\bturvas(e|t|est|es|el|ele|ega|mul\w*|maa\w*|väl\w*)?\b|jääksoo|kõdusoo|\bsoo(d|de|alad|alade|mets\w*|taast\w*|s|st)\b|\braba(de|s|st|mets\w*)?\b|madalsoo|"
    r"kūdr|purv|"
    r"\bmoor|moore\b|hochmoor|niedermoor|\btorf|wiedervernäss|anmoor", re.I)
SOIL = re.compile(r"organic soils?|organogenic|eloperäi|multamai|turvemai|soil organic carbon|soil carbon|maaperän hiil|hiiliviljel|carbon farming|"
                  r"humusaufbau|bodenkohlenstoff|lulucf|maankäyttösektor|mulla süsinik|augsnes ogle|organiskās augsn", re.I)
ENERGY_ONLY = re.compile(r"turpeen energiakäyt|energiaturve|turve-energia|turpeen poltto|peat (fired|power|energy)|turbakütt|katlamaja|"
                         r"kūdras izmantošan\w* enerģētik|torfkraft|harvesting and export", re.I)
RESTORE = re.compile(r"ennallist|vettämi|vetty|kosteiko|rewet|restor|wiedervern|renatur|taastam|atjauno|återvät|jälkikäyt", re.I)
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
    if pn or len(pd) >= 2 or (pd and sd) or (pd and RESTORE.search(name + " " + desc)):
        return "turvemaa", ""
    if SOIL.search(name) or len(sd) >= 2:
        return "maaperä", ""
    return None, "turvemaa- tai maaperäaihe ei ole hankkeen ydin (osumia kuvauksessa: %d)" % len(pd | sd)


def screen(rows, src):
    """Palauttaa (pidettävät, hylätyt); hylätyt ovat (rivi, peruste) -pareja."""
    keep, rejected, seen = [], [], set()
    for r in rows:
        # Osoite ei yksin kelpaa avaimeksi: osalla lähteistä (RTK) kaikilla riveillä on sama hakusivun osoite
        key = (r["url"].split("/sv/")[-1], fold(r["hanke_nimi"])) if src != "6" else (r["lyhenne"] or r["hanke_nimi"])
        if key in seen:
            continue
        seen.add(key)
        if any(x.lower() in r["hanke_nimi"].lower() for x in MANUAL_EXCLUDE):
            rejected.append((r, "käsin tarkistettu väärä osuma")); continue
        yrs = [int(x[:4]) for x in (r["alku"], r["loppu"]) if x[:4].isdigit()]
        if yrs and max(yrs) < 2014:
            rejected.append((r, "päättynyt ennen 2014")); continue
        if src in NOT_PROJECT:
            rejected.append((r, "julkaisu, ei hanke")); continue
        kind, why = score(r)
        if kind:
            keep.append(r)
        else:
            rejected.append((r, why))
    return keep, rejected


def kirjaa(entries):
    """Lisää käsitellyt ehdokkaat muistiin; entries = (rivi, päätös, peruste)."""
    keys, _ = kasitellyt()
    today = datetime.date.today().isoformat()
    new = KASITELLYT.exists()
    with open(KASITELLYT, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=KASITELLYT_FIELDS)
        if not new:
            w.writeheader()
        n = 0
        for r, paatos, peruste in entries:
            k = (r["lahde"], fold(r["hanke_nimi"]))
            if k in keys:
                continue
            keys.add(k); n += 1
            w.writerow({"lahde": r["lahde"], "hanke_nimi": " ".join(r["hanke_nimi"].split())[:200], "paatos": paatos, "peruste": peruste,
                        "pvm": today, "url": r.get("url", "")})
    return n


def main(folder, record=False, to_results=False):
    folder = Path(folder)
    stats, kept_all, rejected_all = [], [], []
    for f in sorted(folder.glob("[0-9]*-20??-??-??.csv")):
        with open(f, encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            if record:
                f.unlink()
            continue
        keep, rejected = screen(rows, rows[0]["lahde"])
        stats.append((f.name, len(rows), len(keep)))
        kept_all += [(f.name, r) for r in keep]
        rejected_all += [(r, "hylätty seulassa", why) for r, why in rejected]
        if to_results and keep:
            out = ROOT / "hakulahteet" / "tulokset" / f.name.replace(".csv", "-seulottu.csv")
            with open(out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=FIELDS, quoting=csv.QUOTE_NONNUMERIC); w.writeheader(); w.writerows(keep)
        if record:
            if keep:
                with open(f, "w", newline="", encoding="utf-8") as fh:
                    w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); w.writerows(keep)
            else:
                f.unlink()
    lines = ["# Automaattihaun ehdokkaat", "",
             f"_Seulottu {datetime.date.today().isoformat()} skriptillä `scripts/haku/seulo.py`._", "",
             "| Tiedosto | Haun osumia | Seulan läpäisseitä |", "|---|---|---|"]
    lines += [f"| `{n}` | {a} | {b} |" for n, a, b in stats]
    lines += ["", f"Yhteensä {sum(s[1] for s in stats)} osumaa, joista {len(kept_all)} tarkistettavaa ehdokasta.", ""]
    if kept_all:
        lines += ["## Tarkistettavat", "", "| Lähde | Hanke | Vuodet | Toteuttaja |", "|---|---|---|---|"]
        for n, r in kept_all:
            name = " ".join(r["hanke_nimi"].split()).replace("|", "/")[:110]
            link = f"[{name}]({r['url']})" if r["url"].startswith("http") else name
            lines.append(f"| {r['lahde']} | {link} | {r['alku'][:4]}–{r['loppu'][:4]} | {r['toteuttaja'].replace('|', '/')[:50]} |")
    (folder / "ehdokkaat.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if record:
        n = kirjaa(rejected_all)
        print(f"kasitellyt.csv: {n} uutta hylättyä kirjattu")
    for s_ in stats:
        print("%-36s %4d osumaa, %4d läpäisi seulan" % s_)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0] if args else OUT, record="--kirjaa" in sys.argv, to_results="--tuo" in sys.argv)
