"""Kokeilu: EU CAP Networkin sivutuksen muunnelmat sivuille, jotka palauttivat ensimmäisen sivun."""
import re, time, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
C = "https://eu-cap-network.ec.europa.eu/projects/"
def first(u):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60).read().decode("utf-8", "replace")
    except Exception as e:
        return f"virhe {e}"
    l = [h for h in dict.fromkeys(re.findall(r'href="(/projects/[^"?#]+_(?:en|de|fr))"', b)) if "practice-abstracts" not in h]
    return f"{len(b)} {len(l)} {l[0][10:60] if l else ''} | viimeinen sivu: {max([int(x) for x in re.findall(r'[?&]page=(\d+)', b)] or [0])}"
for p in (0, 5, 6, 7, 10, 11, 50, 300, 600):
    for v in (f"search_en?page={p}", f"search_en?page={p}&x={p}", f"search_de?page={p}", f"search_fr?page={p}", f"search_en?page={p}&f%5B0%5D=project_type%3Aoperational_group_project"):
        print(p, v[:40], "=>", first(C + v)); time.sleep(1.5)
