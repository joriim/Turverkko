"""Kokeilu: Förderkatalogin sivutus, Hankeikkunan rajapinta, maainfo.ee:n projektilistat, EMRA:n JTF-tuensaajat."""
import json, re, urllib.error, urllib.request, urllib.parse, http.cookiejar
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def req(u, data=None, enc="utf-8", ref=None, accept=None):
    h = {"User-Agent": UA}
    if ref: h["Referer"] = ref
    if accept: h["Accept"] = accept
    try:
        r = op.open(urllib.request.Request(u, data=urllib.parse.urlencode(data, encoding="iso-8859-15").encode() if data else None, headers=h), timeout=90)
        return r.status, r.read(3_000_000).decode(enc, "replace"), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.read(3000).decode("utf-8", "replace"), u
    except Exception as e:
        return None, str(e), u
def txt(b): return re.sub(r"\s+", " ", re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", b, flags=re.S))
F = "https://foerderportal.bund.de/foekat/jsp/"
st, b, fu = req(F + "SucheAction.do?actionMode=searchmask", enc="latin-1")
act = re.search(r'id="searchForm"[^>]*action="([^"]+)"', b).group(1)
st, b, fu = req("https://foerderportal.bund.de" + act + "?actionMode=searchlist", {"suche.detailSuche": "false", "suche.schnellSuche": "%Paludi%", "submitAction": "Schnellsuche starten"}, enc="latin-1", ref=fu)
print("FOEKAT kaikki hrefit:", sorted(set(re.sub(r";jsessionid=\w+", "", h) for h in re.findall(r'href="([^"]+)"', b) if "view" not in h))[:60])
print("FOEKAT onclick:", sorted(set(re.findall(r'onclick="([^"]+)"', b)))[:20])
for pt in ["csv", "xls", "xlsx", "excel"]:
    st, d, _ = req(F + f"SucheAction.do?actionMode=print&presentationType={pt}", enc="latin-1")
    print("FOEKAT print", pt, st, len(d), d[:300].replace("\n", " "))
for u in ["https://api.hankeikkuna.fi/v3/api-docs", "https://api.hankeikkuna.fi/api/v3/api-docs", "https://api.hankeikkuna.fi/api/swagger-initializer.js"]:
    st, b2, fu = req(u, accept="application/json"); print(f"\nHANKEIKKUNA {u} {st} {len(b2)}\n", b2[:4000])
st, b3, fu = req("https://www.emra.ie/eu-jtf/beneficiaries/")
print("EMRA linkit:", [h for h in re.findall(r'href="([^"]+)"', b3) if re.search(r"\.(xlsx?|csv|pdf)|operation|project|uploads", h, re.I)][:30])
