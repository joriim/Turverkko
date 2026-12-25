"""Kokeilu: SweCRIS (julkinen avain), EPA Research -tietokanta, research.fi:n rahoittajat, EMRA:n valittujen toimien luettelo, maainfo."""
import json, re, urllib.error, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
def req(u, data=None, h=None, n=2_000_000):
    hh = {"User-Agent": UA}; hh.update(h or {})
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, data=data, headers=hh), timeout=90)
        return r.status, r.read(n).decode("utf-8", "replace"), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.read(1500).decode("utf-8", "replace"), u
    except Exception as e:
        return None, f"{type(e).__name__} {e}", u
def txt(b): return re.sub(r"\s+", " ", re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", b, flags=re.S))
# 1 SweCRIS
st, b, _ = req("https://www.vr.se/english/swecris/swecris-api.html")
tok = re.findall(r"VRSwecrisAPI[\w-]+", b); print("SWECRIS avain sivulta:", st, tok[:3])
tok = tok[0] if tok else "VRSwecrisAPI2024-1"
for u in ["https://swecris-api.vr.se/swagger/v1/swagger.json", "https://swecris-api.vr.se/v1/swagger.json"]:
    st, b, _ = req(u)
    print("SWECRIS swagger", u, st, len(b))
    try:
        d = json.loads(b)
        for p, ops in d["paths"].items():
            for m, o in ops.items(): print("   ", m.upper(), p, [x.get("name") for x in o.get("parameters", [])])
    except Exception as e: print("   ", b[:300])
for u in ["https://swecris-api.vr.se/v1/projects/search?searchText=torvmark", "https://swecris-api.vr.se/v1/scp/export?search=torvmark&format=json",
          "https://swecris-api.vr.se/v1/projects?searchText=torvmark&size=3", "https://swecris-api.vr.se/v1/fundingorganisations"]:
    st, b, _ = req(u, h={"Authorization": "Bearer " + tok, "Accept": "application/json"}); print("SWECRIS", u[-55:], st, len(b), b[:700])
# 2 EPA
base = "https://www.epa.ie/our-services/research/epa-funded-research/epa-funded-projects/"
for u in [base, base + "research-data-table-dev/", base + "research-climate-data-table-dev/"]:
    st, b, fu = req(u, n=8_000_000)
    links = sorted(set(re.findall(r'href="([^"]*data-table-dev/[^"]+\.php)"', b)))
    print("\nEPA", u[-40:], st, fu[-60:], len(b), "hankelinkkejä", len(links), links[:5])
    print("   json/js:", sorted(set(re.findall(r'["\']([^"\']+\.(?:json|csv)[^"\']*)["\']', b)))[:15], "| taulukkorivejä", b.count("<tr"))
    i = b.find("<tr"); print("   rivi:", b[i:i+1500].replace("\n", " ") if i > 0 else txt(b)[:600])
st, b, _ = req(base + "research-data-table-dev/peat-hub-ireland.php"); i = b.find("Project Search Result"); print("EPA detalji:", txt(b[i:])[:2500])
# 3 research.fi rahoittajat
body = {"size": 0, "aggs": {"f": {"terms": {"field": "funderNameFi.keyword", "size": 300}}}}
st, b, _ = req("https://researchfi-api-production.2.rahtiapp.fi/portalapi/funding/_search", data=json.dumps(body).encode(), h={"Content-Type": "application/json"})
try: print("\nRESEARCHFI rahoittajat:", [(x["key"], x["doc_count"]) for x in json.loads(b)["aggregations"]["f"]["buckets"]])
except Exception as e: print("RESEARCHFI", st, b[:500])
# 4 EMRA
st, b, _ = req("https://www.emra.ie/eu-jtf/beneficiaries/")
print("\nEMRA tiedostot:", sorted(set(re.findall(r'href="([^"]+\.(?:xlsx?|csv|pdf))"', b)))[:10], re.findall(r'<a[^>]+href="([^"]+)"[^>]*>[^<]*(?:List of Selected|Click to download)[^<]*<', b)[:5])
print("EMRA hankesivut:", sorted(set(h for h in re.findall(r'href="(https://www\.emra\.ie/[a-z0-9-]+/)"', b) if re.search(r"sphagnum|wetland|peat|bog|rewet|paludi|farm", h)))[:20])
# 5 maainfo
st, b, _ = req("https://www.maainfo.ee/projektid?page=1"); print("\nMAAINFO lopussa:", re.findall(r'<li class="pager[^>]*>.*?</li>', b, re.S)[-3:], re.findall(r'data-drupal-views-infinite-scroll[^>]*>|views/ajax[^"\']*|"view_name":"[^"]+"|"view_display_id":"[^"]+"', b)[:6])
