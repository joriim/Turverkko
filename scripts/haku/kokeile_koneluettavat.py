"""Kokeilu, vaihe 3: Förderkatalogin pikahaku, Projektatlas Niedersachsenin data ja RTK:n avoin data."""
import re, urllib.error, urllib.request, urllib.parse, http.cookiejar
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def req(u, data=None, enc="utf-8"):
    try:
        r = op.open(urllib.request.Request(u, data=urllib.parse.urlencode(data, encoding="iso-8859-15").encode() if data else None,
                                           headers={"User-Agent": UA}), timeout=90)
        return r.status, r.read(4_000_000).decode(enc, "replace"), r.headers.get("Content-Type", ""), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.read(2000).decode("utf-8", "replace"), "", u
    except Exception as e:
        return None, str(e), "", u
F = "https://foerderportal.bund.de/foekat/jsp/"
st, b, *_ = req(F + "SucheAction.do?actionMode=searchmask", enc="latin-1")
q = re.search(r'<form title="Eingabeformular f.r die Schnellsuche".*?</form>', b, re.S)
print("PIKAHAKULOMAKE:", re.findall(r"<input[^>]*>", q.group(0)) if q else None)
for term in ["Moor", "Torf", "Paludikultur", "Wiedervernässung"]:
    st, b, *_ = req(F + "SucheAction.do?actionMode=searchlist", {"suche.detailSuche": "false", "suche.schnellSuche": term, "submitAction": "Schnellsuche starten"}, enc="latin-1")
    n = re.search(r"Suchergebnis\s*&nbsp;\((\d+)", b)
    print("FOEKAT", term, st, n.group(1) if n else "?", "| sivutus:", sorted(set(re.findall(r'href="([^"]*actionMode=(?:searchlist|browse|page)[^"]*)"', b)))[:6])
    print("  ", re.findall(r'actionMode=view&amp;fkz=([^"&]+)', b)[:12])
import json, io, zipfile
st, b, ct, fu = req("https://projektatlas.europa-fuer-niedersachsen.de/sites/default/files/dd_map/geojson.json")
print("\nGEOJSON", st, ct, len(b))
try:
    g = json.loads(b); fs = g.get("features", g if isinstance(g, list) else [])
    print("  kohteita", len(fs)); print("  ", json.dumps(fs[0], ensure_ascii=False)[:1500]); print("  ", json.dumps(fs[1], ensure_ascii=False)[:800])
except Exception as e:
    print("  ei JSON", e, b[:500])
st, b, ct, fu = req("https://projektatlas.europa-fuer-niedersachsen.de/de/projekte")
print("PROJEKTE", st, len(b), sorted(set(re.findall(r'href="(/de/(?:projekte|foerderprojekte)/[^"]+)"', b)))[:10], re.findall(r'(?:views/ajax|page=\d+|data-drupal-views[^ ]*)', b)[:5])
for tok in ["Mig46PpedQosEam", "t43XTAcZce4NeMG"]:
    for u in [f"https://pilv.rtk.ee/s/{tok}", f"https://pilv.rtk.ee/s/{tok}/download"]:
        try:
            r = op.open(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=120); data = r.read(60_000_000)
            print("PILV", u, r.status, r.headers.get("Content-Type"), r.headers.get("Content-Disposition"), len(data))
            if data[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(data)); print("   ", [(i.filename, i.file_size) for i in z.infolist()][:30])
            else:
                t = data.decode("utf-8", "replace"); print("   ", re.findall(r'data-file="[^"]*"|class="name"[^>]*>[^<]*|<title>[^<]*', t)[:20], sorted(set(re.findall(r'[\w ._-]+\.xlsx?', t)))[:20])
        except Exception as e:
            print("PILV", u, "virhe", e)
