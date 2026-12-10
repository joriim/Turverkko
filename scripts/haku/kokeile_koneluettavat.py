"""Kokeilu: aja Förderkatalog-haku ja tulosta CSV lokiin; Hankeikkunan rajapintakuvaus."""
import re, runpy, sys, urllib.request
sys.path.insert(0, "scripts/haku")
print("#####CSV foerderkatalog")
runpy.run_path("scripts/haku/foerderkatalog.py", run_name="__main__")
print("#####LOPPU foerderkatalog")
UA = "Mozilla/5.0 Turverkko/1.0"
b = urllib.request.urlopen(urllib.request.Request("https://api.hankeikkuna.fi/api", headers={"User-Agent": UA}), timeout=60).read().decode()
print("HANKEIKKUNA api-sivu:", b[:1500])
for s in re.findall(r'(?:src|href)="([^"]+)"', b):
    u = s if s.startswith("http") else "https://api.hankeikkuna.fi/api/" + s.lstrip("./")
    try:
        t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60).read().decode("utf-8", "replace")
        print("HANKEIKKUNA", u, len(t), re.findall(r'url\s*:\s*["\']([^"\']+)', t)[:5], re.findall(r'["\'](/[a-z0-9/_-]*(?:api-docs|openapi|swagger)[a-z0-9/._-]*)', t)[:5])
    except Exception as e:
        print("HANKEIKKUNA", u, e)
