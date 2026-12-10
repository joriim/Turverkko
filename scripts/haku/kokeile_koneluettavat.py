"""Kokeilu: vastaavatko jäljellä olevat selainlähteet GitHubista, ja miltä niiden hakusivut näyttävät.
Ajetaan työnkulussa Automaattihaku (kokeilu = true, skripti = kokeile_koneluettavat.py)."""
import re, time, urllib.error, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
URLS = [
    ("18 EPA Research haku", "https://www.epa.ie/search/?q=peatland"),
    ("18 EPA Research julkaisut", "https://www.epa.ie/publications/research/"),
    ("21 Förderkatalog", "https://foerderportal.bund.de/foekat/jsp/SucheAction.do?actionMode=searchmask"),
    ("21 Förderkatalog lista", "https://foerderportal.bund.de/foekat/jsp/SucheAction.do?actionMode=searchlist&suche.themaSuche=Moor"),
    ("19 Europa für Niedersachsen", "https://www.europa-fuer-niedersachsen.niedersachsen.de/startseite/"),
    ("19 ELER Projekte", "https://www.ml.niedersachsen.de/startseite/themen/eu_forderung_pfeil/"),
    ("15 Lauku atbalsta dienests", "https://www.lad.gov.lv/lv/projektu-meklesana"),
    ("12 Struktuurivahendid", "https://www.struktuurifondid.ee/et/projektid"),
    ("12 RTK", "https://www.rtk.ee/toetatud-projektid"),
    ("16 CAP Network Ireland", "https://www.capnetworkireland.ie/eip"),
    ("17 EMRA", "https://www.emra.ie/eu-just-transition-fund/"),
    ("32 Maainfo EIP", "https://www.maainfo.ee/index.php?page=3870"),
    ("26 mmm.fi", "https://mmm.fi/hiilestakiinni"),
]
for name, u in URLS:
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=40) as r:
            b = r.read(800_000).decode("utf-8", "replace"); st = r.status; fu = r.geturl()
    except urllib.error.HTTPError as e:
        b = e.read(3000).decode("utf-8", "replace"); st = e.code; fu = u
    except Exception as e:
        print(f"\n===== {name}: virhe {type(e).__name__} {str(e)[:100]}\n{u}"); continue
    t = re.search(r"<title[^>]*>(.*?)</title>", b, re.S)
    print(f"\n===== {name}: {st} {len(b)} merkkiä\n{fu}\nTITLE: {(t.group(1).strip() if t else '')[:120]}")
    print("LOMAKKEET:", re.findall(r"<form[^>]*>", b, re.I)[:4])
    print("KENTÄT:", sorted(set(re.findall(r"<(?:input|select)[^>]*name=[\"']([^\"']+)", b, re.I)))[:30])
    for h, txt in [l for l in re.findall(r'href="([^"]+)"[^>]*>([^<]{8,120})<', b) if re.search(r"projekt|project|research|eip|hanke|toetus|detail", l[0], re.I)][:15]:
        print("LINKKI:", h[:140], "|", txt.strip()[:90])
    time.sleep(1.5)
