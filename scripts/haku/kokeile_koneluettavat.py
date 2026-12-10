"""Kokeilu: Hankeikkunan rajapintakuvaus ja maainfo.ee:n projektisivujen rakenne."""
import json, re, urllib.request
UA = "Mozilla/5.0 Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
def get(u, accept=None):
    h = {"User-Agent": UA}
    if accept: h["Accept"] = accept
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=60); return r.status, r.read(3_000_000).decode("utf-8", "replace")
    except Exception as e:
        return None, str(e)
for u in ["https://api.hankeikkuna.fi/swagger/api_v2/swagger-initializer.js", "https://api.hankeikkuna.fi/swagger/swagger-initializer.js"]:
    st, b = get(u); print("HANKEIKKUNA", u, st, b[:1200])
    for spec in re.findall(r'url\s*:\s*["\']([^"\']+)', b):
        su = spec if spec.startswith("http") else "https://api.hankeikkuna.fi" + ("" if spec.startswith("/") else "/swagger/api_v2/") + spec
        st2, s2 = get(su, "application/json")
        print("SPEC", su, st2, len(s2))
        try:
            d = json.loads(s2)
            for p, ops in d.get("paths", {}).items():
                for m, o in ops.items():
                    print("  ", m.upper(), p, "|", o.get("summary", ""), "|", [x.get("name") for x in o.get("parameters", [])])
        except Exception as e:
            print("  ei JSON", e, s2[:300])
st, b = get("https://www.maainfo.ee/projektid")
print("MAAINFO sivut:", sorted(set(re.findall(r'href="[^"]*[?&]page=(\d+)', b)), key=int)[-3:])
st, d = get("https://www.maainfo.ee/projektid/vedelsonniku-ja-silomahla-ringmajandusliku-kooskaitlemise-moju-rohumaa-mulla-ja")
i = d.find("<main"); t = re.sub(r"\s+", " ", re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", d[i:], flags=re.S)); print("MAAINFO detalji:", t[:3000])
