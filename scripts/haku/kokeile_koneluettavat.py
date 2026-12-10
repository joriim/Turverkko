"""Kokeilu, vaihe 2: Förderkatalogin hakulistan rakenne, Projektatlas Niedersachsen ja RTK:n tuettujen hankkeiden data.
Ajetaan työnkulussa Automaattihaku (kokeilu = true, skripti = kokeile_koneluettavat.py)."""
import re, urllib.error, urllib.request, http.cookiejar
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(u):
    try:
        with op.open(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60) as r:
            return r.status, r.read(3_000_000).decode("latin-1" if "foerder" in u else "utf-8", "replace"), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, e.read(2000).decode("utf-8", "replace"), ""
    except Exception as e:
        return None, str(e), ""
st, b, _ = get("https://foerderportal.bund.de/foekat/jsp/SucheAction.do?actionMode=searchlist&suche.themaSuche=Moor")
txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " | ", b))
i = txt.find("FKZ")
print("FOEKAT", st, len(b), "\n", txt[max(0, i - 300):i + 3500])
print("FOEKAT linkit:", sorted(set(re.findall(r'href="([^"]*(?:actionMode|export|csv|xls)[^"]*)"', b)))[:20])
st, b, ct = get("https://projektatlas.europa-fuer-niedersachsen.de/")
print("\nATLAS", st, ct, len(b), re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"', b)[:10], re.findall(r'["\'](/api/[^"\']+|https?://[^"\']*api[^"\']*)["\']', b)[:20])
print(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b))[:1500])
st, b, _ = get("https://www.rtk.ee/toetatud-projektid")
print("\nRTK linkit:", sorted(set(re.findall(r'href="([^"]*(?:\.xlsx|\.csv|andmed|projekt|toetatud|opendata|avaandmed)[^"]*)"', b, re.I)))[:30])
i = b.find("Toetatud projektid"); print(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b[i:i + 20000]))[:3000])
