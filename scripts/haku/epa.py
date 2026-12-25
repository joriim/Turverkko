"""EPA Research -haku (lähde 18): Irlannin ympäristöviraston rahoittamat tutkimushankkeet ja kansallinen ilmastotutkimustietokanta.

EPA julkaisee kaksi hakutaulukkoa, joissa kaikki hankkeet ovat yhdellä sivulla (EPA Research Database ja National
Climate Research Database; jälkimmäisessä myös DAFM:n, SFI:n ja muiden rahoittajien hankkeet). Otsikot seulotaan
suo- ja turvesanoilla, ja osumien hankesivuilta luetaan tiivistelmä. Hakijoiden nimiä ei kirjata.
Tulos: hakulahteet/automaattihaku/18-epa-<pvm>.csv tarkistettavaksi.
"""
import csv, datetime, html, os, re, sys, time, urllib.request
from yhteinen import EXCLUDE, FIELDS, fold, known, write

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
BASE = "https://www.epa.ie/our-services/research/epa-funded-research/epa-funded-projects/"
TABLES = ["research-data-table-dev/", "research-climate-data-table-dev/"]
PEAT = re.compile(r"peat|\bbogs?\b|\bfens?\b|\bmires?\b|rewet|re-wet|paludicult|sphagnum|organic soils?|carbon[- ]rich soils?|histosol|"
                  r"soil carbon|soil organic carbon|carbon farming", re.I)
NOT = re.compile(r"constructed wetland|salt marsh", re.I)
LABELS = ["Project title", "Primary Funding Agency", "Co-Funding Organisation(s)", "Lead Organisation", "Lead Applicant", "Project Abstract",
          "Grant Approved", "Research Hub", "Research Theme", "Start Date", "Initial Projected Completion Date", "Completion Date",
          "Project Start Date", "Project End Date", "Theme", "Call", "Status"]


def get(u, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(5)


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", s, flags=re.S))).strip()


def detail(u):
    """Hankesivun kentät sanakirjana: otsikkotekstit toimivat erottimina."""
    t = text(get(u))
    i = t.find("Project title")
    t = t[i:] if i >= 0 else t
    pos = sorted((m.start(), lab) for lab in LABELS for m in [re.search(re.escape(lab), t)] if m)
    out = {}
    for n, (p, lab) in enumerate(pos):
        end = pos[n + 1][0] if n + 1 < len(pos) else min(len(t), p + 3000)
        out.setdefault(lab, t[p + len(lab):end].strip(" :"))
    return out, t


def year(s):
    m = re.search(r"(19|20)\d\d", s or "")
    return m.group(0) if m else ""


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    cand = {}
    for tb in TABLES:
        page = get(BASE + tb)
        for row in re.findall(r"<tr>(.*?)</tr>", page, re.S):
            cells = re.findall(r"<td>(.*?)</td>", row, re.S)
            if len(cells) < 6:
                continue
            m = re.search(r'href="([^"]+)"[^>]*>(.*?)</a>', cells[5], re.S)
            if not m:
                continue
            title = text(m.group(2))
            if "â€" in title:  # ilmastotietokannan sivu on osin väärin koodattu
                try:
                    title = title.encode("cp1252").decode("utf-8")
                except UnicodeError:
                    pass
            title = title.replace("\ufffd", "’")
            if not PEAT.search(title) or NOT.search(title) or EXCLUDE.search(title):
                continue
            cand.setdefault(re.sub(r"[^a-z0-9]", "", title.lower()), dict(code=text(cells[0]), funder=text(cells[1]), cofund=text(cells[2]), org=text(cells[3]),
                                              title=title, url=m.group(1), theme=text(cells[-1])))
    print(f"EPA: {len(cand)} otsikko-osumaa", file=sys.stderr)
    rows = []
    for k, c in cand.items():
        if fold(c["title"]) in names or c["url"] in urls:
            continue
        try:
            d, raw = detail(c["url"])
        except Exception as e:  # noqa: BLE001
            print(f"EPA {c['url']}: {e}", file=sys.stderr); d, raw = {}, ""
        time.sleep(1)
        code_year = re.match(r"(\d{4}|\d{2})-", c["code"])
        cy = code_year.group(1) if code_year else ""
        cy = ("20" + cy) if len(cy) == 2 else cy
        start = year(d.get("Project Start Date") or d.get("Start Date")) or cy
        end = year(d.get("Project End Date") or d.get("Completion Date") or d.get("Initial Projected Completion Date"))
        if (end or start) and (end or start) < ("2014" if end else "2011"):
            continue
        grant = re.sub(r"[^\d.]", "", (d.get("Grant Approved") or "").split(" ")[0] if d.get("Grant Approved") else "")
        cof = c["cofund"] if c["cofund"].lower() not in ("n/a", "none", "") else ""
        rows.append({
            "lahde": "18", "haettu": today, "hakusana": "EPA Research Database ja National Climate Research Database; otsikon seulonta",
            "hanke_nimi": c["title"], "maa": "IE", "rahasto": "Kansallinen – " + c["funder"], "alku": start, "loppu": end,
            "toteuttaja": c["org"], "budjetti_eur": str(round(float(grant))) if re.fullmatch(r"\d+(\.\d+)?", grant or "") else "",
            "kuvaus": (f"Hankekoodi {c['code']}. " + (f"Yhteisrahoittaja: {cof}. " if cof else "") + (d.get("Project Abstract") or ""))[:1700],
            "url": c["url"],
        })
    print(f"EPA: {len(rows)} ehdokasta", file=sys.stderr)
    write(f"18-epa-{today}.csv", rows)
    if os.environ.get("TULOSTA_CSV"):
        w = csv.DictWriter(sys.stdout, fieldnames=FIELDS, extrasaction="ignore"); w.writeheader(); w.writerows({k: r.get(k, "") for k in FIELDS} for r in rows)


if __name__ == "__main__":
    main()
