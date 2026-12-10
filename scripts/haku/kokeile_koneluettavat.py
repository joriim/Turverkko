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
print("FOEKAT linkit:", sorted(set(re.sub(r";jsessionid=\w+", "", h) for h in re.findall(r'href="([^"]*SucheAction[^"]*)"', b)))[:40])
print("FOEKAT rivejä sivulla:", len(set(re.findall(r"actionMode=view&amp;fkz=([^\"&]+)", b))))
v = re.findall(r'href="([^"]*actionMode=view&amp;fkz=[^"]+)"', b)
if v:
    st, d, _ = req("https://foerderportal.bund.de/foekat/jsp/" + re.sub(r";jsessionid=\w+", "", v[0]).replace("&amp;", "&"), enc="latin-1")
    print("FOEKAT detalji:", txt(d)[:2500])
for u in ["https://api.hankeikkuna.fi/api", "https://api.hankeikkuna.fi/api/hankkeet?hakusana=turve", "https://api.hankeikkuna.fi/api/v1/hankkeet?q=turve"]:
    st, b, fu = req(u, accept="application/json"); print(f"\nHANKEIKKUNA {u} {st} {fu} {len(b)}\n", b[:3000])
for u in ["https://www.maainfo.ee/projektid?valdkond=Muld", "https://www.maainfo.ee/projektid?page=1", "https://www.maainfo.ee/rakendusuuringud"]:
    st, b, fu = req(u)
    print(f"\nMAAINFO {u} {st} {fu}", "filtrit:", sorted(set(re.findall(r'href="(/projektid\?[^"]+)"', b)))[:30])
    print("   projektit:", re.findall(r'href="/projektid/([^"]+)"', b)[:30])
st, b, fu = req("https://www.emra.ie/eu-jtf/beneficiaries/")
i = b.find("<main") if "<main" in b else b.find("entry-content"); t = txt(b[i:]); j = t.find("Beneficiar"); print("\nEMRA", t[j:j+3000])
