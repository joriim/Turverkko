"""Kokeilu: Förderkatalogin haun vastaus, LAD:n ja maainfo.ee:n hankesivut, EMRA:n JTF-hankkeet."""
import re, urllib.error, urllib.request, urllib.parse, http.cookiejar
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def req(u, data=None, enc="utf-8", ref=None):
    h = {"User-Agent": UA}
    if ref: h["Referer"] = ref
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
act = re.search(r'id="searchForm"[^>]*action="([^"]+)"', b); act = act.group(1) if act else None
print("FOEKAT action", act, fu)
st, b, fu = req("https://foerderportal.bund.de" + act + "?actionMode=searchlist" if act else F,
                {"suche.detailSuche": "false", "suche.schnellSuche": "Moor", "submitAction": "Schnellsuche starten"}, enc="latin-1", ref=fu)
print("FOEKAT post", st, fu, len(b)); t = txt(b); i = t.find("Suchergebnis"); print(t[max(0,i-200):i+1500] if i >= 0 else t[:2000])
for term in ["%Moor%", "%Torf%", "%Paludi%", "%vernäss%"]:
    st, b, fu = req(F + "SucheAction.do?actionMode=searchmask", enc="latin-1")
    act = re.search(r'id="searchForm"[^>]*action="([^"]+)"', b).group(1)
    st, b, fu = req("https://foerderportal.bund.de" + act + "?actionMode=searchlist",
                    {"suche.detailSuche": "false", "suche.schnellSuche": term, "submitAction": "Schnellsuche starten"}, enc="latin-1", ref=fu)
    n = re.search(r"Suchergebnis\s*&nbsp;\((\d+)", b)
    print("FOEKAT", term, st, n.group(1) if n else "?", "|", sorted(set(re.findall(r'href="([^"]*(?:listrowfrom|rowfrom|page|browse)[^"]*)"', b)))[:4])
    t = txt(b); i = t.find("FKZ"); print("   ", t[i:i+1200])
for u in ["https://www.emra.ie/eu-jtf/beneficiaries/", "https://www.maainfo.ee/projektid", "https://www.lad.gov.lv/lv/projekti",
          "https://www.lad.gov.lv/lv/leadersvva-projekti", "https://hankeikkuna.fi/", "https://www.hankeikkuna.fi/fi/haku?q=turve"]:
    st, b, fu = req(u)
    print(f"\n=== {u} {st} {fu} {len(b)}")
    print("   ", txt(b)[:1500])
    print("   LINKIT:", [h for h in re.findall(r'href="([^"#]+)"', b) if re.search(r"xls|csv|pdf|projekt|project|api|eip|benef", h, re.I)][:40])
