"""RTK-haku (lähde 12): Viron EU-rahastojen tuetut hankkeet Riigi Tugiteenuste Keskuksen Excel-taulukoista.

RTK julkaisee tuettujen hankkeiden taulukot pilvikansiossa (Nextcloud-jako, ladattavissa zip-pakettina):
2007–2013 ja 2014+ rakennerahastot (ÜKP, ÕÜF/JTF, RRF, Norja-ETA), 2021–2027 Kohesio-raportti ja
kansalliset ohjelmat. Taulukot luetaan ilman lisäkirjastoja (xlsx_lue.py) ja rivit seulotaan nimestä ja
tiivistelmästä virolaisilla turve- ja suosanoilla sekä yhteisellä rajauksella. Tuensaajista kirjataan vain
oikeushenkilöt (rekisterikoodi on täytetty). Tulos: hakulahteet/automaattihaku/12-rtk-<pvm>.csv.
"""
import csv, datetime, io, os, re, sys, urllib.request, zipfile
from yhteinen import SCOPE, EXCLUDE, FIELDS, fold, known, write, UA
from xlsx_lue import sheets

ZIP = "https://pilv.rtk.ee/s/Mig46PpedQosEam/download"
PAGE = "https://www.rtk.ee/toetuste-ulevaated-oigusaktid/ulevaade-toetatud-projektidest/toetatud-projektid"
EE = re.compile(r"\bturba\w*|\bturvas\w*|\braba(de|d|s|l|st|le|ala|alad|alade|metsa\w*)?\b|\bsoo(d|de|ala|alad|alade|alal|st|s|le|metsa\w*|"
                r"taim\w*|elupaik\w*|kooslus\w*|stik\w*|niidu\w*)?\b|\bmärgal\w*|\bmadalsoo\w*|\bsiirdesoo\w*|\bkõrgsoo\w*|\bpaludi\w*|"
                r"\bmuld\w*|\bmulla\w*|\bpinnas\w*", re.I)
PLACE = re.compile(r"\b(Raba|Turba|Turbas|Soo)\b(?! taastam)")  # isolla alkukirjaimella: paikannimi
NAME_KEYS = ("Projekti nimi", "Projekti nimetus")
SUM_KEYS = ("Projekti lühikokkuvõte", "Projekti eesmärk ja oodatavad või tegelikud saavutused")


def num(s):
    try:
        return str(round(float(s)))
    except (TypeError, ValueError):
        return ""


def year(s):
    s = s or ""
    if re.fullmatch(r"\d{5}(\.\d+)?", s):  # Excelin päivämääräluku
        return str((datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(s)))).year)
    m = re.search(r"(19|20)\d\d", s)
    return m.group(0) if m else ""


def pick(d, *keys):
    for k in keys:
        if d.get(k):
            return d[k]
    return ""


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    data = urllib.request.urlopen(urllib.request.Request(ZIP, headers={"User-Agent": UA}), timeout=300).read()
    z = zipfile.ZipFile(io.BytesIO(data))
    rows, seen = [], set()
    for fname in sorted(z.namelist(), key=lambda n: ("Kohesio" in n, n)):
        if not fname.endswith(".xlsx") or "2004-2006" in fname or "Vaimne" in fname:
            continue
        for sh, table in sheets(io.BytesIO(z.read(fname))).items():
            hi = next((i for i, r in enumerate(table[:15]) if sum(1 for c in r if re.search(r"nimi|nimetus|saaja", c, re.I)) >= 2), None)
            if hi is None:
                continue
            head = table[hi]
            for r in table[hi + 1:]:
                d = {}
                for k, v in zip(head, r):
                    if k and k not in d:
                        d[k] = v
                name, summ = pick(d, *NAME_KEYS), pick(d, *SUM_KEYS)
                blob = f"{name} {summ}"
                if not name or not (EE.search(blob) or SCOPE.search(blob)) or EXCLUDE.search(blob):
                    continue
                if d.get("Toetuse saaja", "").strip() == "Eraisik":  # yksityishenkilöiden liittymä- ja remonttituet
                    continue
                if PLACE.search(name) and not EE.search(summ):  # Raba tn 5, Turba alevik: kadun- ja paikannimiä
                    continue
                nr = d.get("Projekti number", "")
                key = nr or fold(name)
                if key in seen or fold(name) in names:
                    continue
                seen.add(key)
                legal = d.get("Toetuse saaja registrikood") or "Projektid seisuga" in fname
                fund = d.get("Asjaomane fond") or d.get("Fond") or ("Kansallinen" if "Projektid seisuga" in fname else "")
                period = d.get("Programmperiood") or ("2021-2027" if "Kohesio" in fname else "")
                desc = (f"Projektinumero {nr}. " if nr else "") + summ
                measure = d.get("Meetme nimetus") or d.get("Erieesmärk") or d.get("Meetme tegevus") or ""
                rows.append({
                    "lahde": "12", "haettu": today, "hakusana": f"RTK:n tuettujen hankkeiden taulukot ({fname.split('/')[-1]}); turve-, suo- ja maaperäsanat",
                    "hanke_nimi": name, "maa": "EE", "alue": d.get("Projekti regioon", "") or d.get("Toetuse saaja asukoht", ""),
                    "rahasto": fund + (f" – {measure}" if measure else ""), "ohjelmakausi": period,
                    "alku": year(pick(d, "Projekti eeldatav alguskuupäev", "Projekti alustamise kuupäev", "Projekti abikõlblikkuse alguskuupäev")),
                    "loppu": year(pick(d, "Projekti eeldatav lõppkuupäev", "Projekti eeldatav või tegelik lõpuleviimise kuupäev", "Projekti abikõlblikkuse lõppkuupäev")),
                    "toteuttaja": d.get("Toetuse saaja", "") if legal else "",
                    "budjetti_eur": num(pick(d, "Projekti eelarve", "Projekti kogumaksumus", "Projekti abikõlblik kogusumma")),
                    "kuvaus": desc[:1500], "url": PAGE,
                })
    print(f"RTK: {len(rows)} ehdokasta", file=sys.stderr)
    write(f"12-rtk-{today}.csv", rows)
    if os.environ.get("TULOSTA_CSV"):
        w = csv.DictWriter(sys.stdout, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
