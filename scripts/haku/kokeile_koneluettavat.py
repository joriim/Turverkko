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
for u in ["https://foerderportal.bund.de/foekat/jsp/SucheAction.do?actionMode=searchlist&suche.schnellSuche=Paludikultur&suche.detailSuche=false",
          "https://foerderportal.bund.de/foekat/jsp/SucheAction.do?actionMode=searchlist&suche.themaSuche%5B0%5D=Paludikultur&suche.detailSuche=true"]:
    st, b, fu = req(u, enc="latin-1"); n = re.search(r"Suchergebnis\s*&nbsp;\((\d+)", b); print("FOEKAT GET", u[-60:], st, n.group(1) if n else "?", re.findall(r"fkz=([^\"&]+)", b)[:8])
for u in ["https://www.lad.gov.lv/lv/", "https://www.lad.gov.lv/lv/atbalsta-veidi", "https://www.maainfo.ee/index.php?page=3870", "https://www.maainfo.ee/index.php?page=3929",
          "https://www.emra.ie/eu-just-transition-fund/", "https://www.capnetworkireland.ie/", "https://www.cap-network-ireland.ie/"]:
    st, b, fu = req(u)
    links = [(h, re.sub(r"\s+", " ", x).strip()) for h, x in re.findall(r'href="([^"#]+)"[^>]*>(.*?)</a>', b, re.S)]
    links = [(h, re.sub(r"<[^>]+>", "", x)[:80]) for h, x in links if re.search(r"projekt|project|eip|innovat|operatiiv|rühm|grup|beneficiar|funded|list|meklē|search", h + x, re.I)]
    print(f"\n=== {u} {st} {fu} {len(b)}"); [print("  ", h[:120], "|", x) for h, x in links[:40]]
