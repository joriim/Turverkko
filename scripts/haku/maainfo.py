"""maainfo.ee-haku (lähde 32): Viron AKIS-portaalin hanke-esimerkit (EIP-innovaatiohankkeet, LEADER, soveltava tutkimus).

Listasivu https://www.maainfo.ee/projektid sivutetaan parametrilla page; hankesivulla ovat tukitoimi, ala, vuodet,
toteuttaja, maakunta, tukisumma ja tiivistelmä. Rivit seulotaan virolaisilla turve-, suo- ja maaperäsanoilla.
Yhteyshenkilöitä ei kirjata. Tulos: hakulahteet/automaattihaku/32-maainfo-<pvm>.csv.
"""
import csv, datetime, html, os, re, sys, time, urllib.request
from yhteinen import SCOPE, EXCLUDE, FIELDS, fold, known, write

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
BASE = "https://www.maainfo.ee"
EE = re.compile(r"\bturba\w*|\bturvas\w*|\braba(de|d|s|st|alad|alade)?\b|\bsoo(d|de|alad|alade|mets\w*|muld\w*)\b|märgal\w*|madalsoo|"
                r"paludi\w*|\bmuld\w*|\bmulla\w*|süsiniku\w*", re.I)
LABELS = ["Toetusmeede", "Valdkond", "Projekti algusaasta", "Projekti lõppaasta", "Projekti elluviija", "Maakond", "Kontakt",
          "Toetuse summa", "Kokkuvõte", "Projekti koduleht", "Partnerid", "Koostööpartnerid", "Tulemused", "Seotud materjalid", "Jaga postitust"]


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", s, flags=re.S))).strip()


def fields(t):
    i = t.find("Toetusmeede")
    t = t[i:] if i >= 0 else t
    pos = sorted((m.start(), lab) for lab in LABELS for m in [re.search(r"\b" + re.escape(lab) + r"\b", t)] if m)
    out = {}
    for n, (p, lab) in enumerate(pos):
        end = pos[n + 1][0] if n + 1 < len(pos) else min(len(t), p + 4000)
        out[lab] = t[p + len(lab):end].strip(" :")
    return out


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    slugs, page = [], 0
    while page < 200:
        new = [s for s in dict.fromkeys(re.findall(r'href="/projektid/([^"?#]+)"', get(f"{BASE}/projektid?page={page}"))) if s not in slugs]
        if not new:
            break
        slugs += new; page += 1; time.sleep(1)
    print(f"maainfo: {len(slugs)} hanketta, {page} sivua", file=sys.stderr)
    rows = []
    for s in slugs:
        url = f"{BASE}/projektid/{s}"
        if url in urls:
            continue
        try:
            b = get(url)
        except Exception as e:  # noqa: BLE001
            print(f"maainfo {s}: {e}", file=sys.stderr); continue
        time.sleep(1)
        m = re.search(r"<h1[^>]*>(.*?)</h1>", b, re.S)
        name = text(m.group(1)) if m else s
        i = b.find("<main")
        f = fields(text(b[i:] if i >= 0 else b))
        summ = f.get("Kokkuvõte", "")
        blob = f"{name} {summ} {f.get('Valdkond', '')}"
        if not (EE.search(blob) or SCOPE.search(blob)) or EXCLUDE.search(blob) or fold(name) in names:
            continue
        amount = re.sub(r"[^\d.,]", "", f.get("Toetuse summa", "")).replace(",", ".")
        try:
            amount = str(round(float(amount)))
        except ValueError:
            amount = ""
        rows.append({
            "lahde": "32", "haettu": today, "hakusana": "maainfo.ee/projektid: kaikki hankesivut, seulonta turve-, suo- ja maaperäsanoilla",
            "hanke_nimi": name, "maa": "EE", "alue": f.get("Maakond", "")[:60], "rahasto": "EAFRD – " + f.get("Toetusmeede", "")[:120],
            "alku": f.get("Projekti algusaasta", "")[:4], "loppu": f.get("Projekti lõppaasta", "")[:4],
            "toteuttaja": f.get("Projekti elluviija", "")[:150], "budjetti_eur": amount,
            "kuvaus": ("Budjetti = tukisumma. " + summ)[:1700], "url": url,
        })
    print(f"maainfo: {len(rows)} ehdokasta", file=sys.stderr)
    write(f"32-maainfo-{today}.csv", rows)
    if os.environ.get("TULOSTA_CSV"):
        w = csv.DictWriter(sys.stdout, fieldnames=FIELDS); w.writeheader(); w.writerows({k: r.get(k, "") for k in FIELDS} for r in rows)


if __name__ == "__main__":
    main()
