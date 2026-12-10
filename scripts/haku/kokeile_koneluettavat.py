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
    st, b, *_ = req(F + "SucheAction.do?actionMode=searchlist", {"suche.schnellSuche": term, "submitAction": "Suchen"}, enc="latin-1")
    n = re.search(r"Suchergebnis\s*&nbsp;\((\d+)", b)
    print("FOEKAT", term, st, n.group(1) if n else "?", "| sivutus:", sorted(set(re.findall(r'href="([^"]*actionMode=(?:searchlist|browse|page)[^"]*)"', b)))[:6])
    print("  ", re.findall(r'actionMode=view&amp;fkz=([^"&]+)', b)[:12])
st, b, ct, fu = req("https://projektatlas.europa-fuer-niedersachsen.de/de/projektatlas")
print("\nATLAS sivu", st, fu, len(b), re.findall(r'(?:data-[a-z-]+|href|src)="([^"]*(?:api|json|views|ajax|projekt)[^"]*)"', b)[:25])
print(re.sub(r"\s+", " ", re.sub(r"<script.*?</script>|<[^>]+>", " ", b, flags=re.S))[:1200])
st, b, ct, fu = req("https://projektatlas.europa-fuer-niedersachsen.de/jsonapi")
print("JSONAPI", st, ct, b[:800])
st, b, *_ = req("https://projektatlas.europa-fuer-niedersachsen.de/themes/custom/dreist/build/assets/main-CZnGhk4D.js")
print("MAINJS", st, len(b), sorted(set(re.findall(r'["\'`](/[a-z0-9_/-]*(?:api|json|projekt|search|map|geo)[a-z0-9_/.?=-]*)', b, re.I)))[:30])
st, b, *_ = req("https://www.rtk.ee/toetuste-ulevaated-oigusaktid/ulevaade-toetatud-projektidest/toetatud-projektid")
i = b.find("<main"); m = b[i:]
print("\nRTK linkit:", sorted(set(re.findall(r'href="([^"#]+)"', m)))[:60])
print(re.sub(r"\s+", " ", re.sub(r"<script.*?</script>|<[^>]+>", " ", m, flags=re.S))[:2500])
