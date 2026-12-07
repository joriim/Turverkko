"""Kokeilu: EURA 2021 -hanketietopalvelun Power BI -malli (upotustunnus, klusteri, mallin rakenne).
Ajetaan työnkulussa Automaattihaku (kokeilu = true, skripti = kokeile_koneluettavat.py)."""
import base64, json, re, urllib.error, urllib.parse, urllib.request

UA = "Mozilla/5.0 Turverkko/1.0 (+https://github.com/joriim/Turverkko)"


def call(url, body=None, headers=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"User-Agent": UA, "Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


st, b = call("https://eura2021.fi/reporting/tiepa/api/reports?language=fi&Hanketiedot")
rep = json.loads(b)
g = rep["reportGroups"][0]
tok, rid, gid, dsid = rep["token"], g["id"], g["embedUrl"].split("groupId=")[1].split("&")[0], g.get("datasetId")
cfg = json.loads(base64.b64decode(urllib.parse.unquote(g["embedUrl"].split("config=")[1]) + "=="))
redirect = cfg["clusterUrl"].rstrip("/")
print("KLUSTERI:", redirect, "| raportti", rid, "| ryhmä", gid, "| datasetti", dsid)
H = {"Authorization": "EmbedToken " + tok, "ActivityId": "00000000-0000-0000-0000-000000000000", "RequestId": "00000000-0000-0000-0000-000000000001"}
st, b = call(redirect + "/metadata/cluster", headers=H)
print("metadata/cluster:", st, b[:300])
hosts = ["https://wabi-north-europe-h-primary-redirect.analysis.windows.net", redirect.replace("-redirect", "-api").lower()]
H["X-PowerBI-HostEnv"] = "Embed for Customers"
m = re.search(r'"FixedClusterUri"\s*:\s*"([^"]+)"', b)
if m:
    hosts.insert(0, m.group(1).rstrip("/").replace("-redirect", "-api"))
for host in hosts:
    for path in [f"/explore/reports/{rid}/modelsAndExploration?preferReadOnlySession=true",
                 f"/explore/reports/{rid}/modelsAndExploration?preferReadOnlySession=true&skipQueryData=true",
                 f"/explore/reports/{rid}/exploration", f"/explore/reports/{rid}/definition", f"/metadata/reports/{rid}"]:
        st, b = call(host + path, headers=H)
        print("\n==", st, host + path, "\n", b[:800])
        if st == 200 and "models" in b:
            d = json.loads(b)
            mid = d["models"][0]["id"]
            print("MALLI:", mid, d["models"][0].get("dbName"))
            for s in d.get("exploration", {}).get("sections", [])[:10]:
                print("SIVU:", s.get("displayName"))
                for v in s.get("visualContainers", [])[:40]:
                    c = json.loads(v.get("config", "{}")).get("singleVisual", {})
                    print("   ", c.get("visualType"), json.dumps(c.get("prototypeQuery", {}), ensure_ascii=False)[:700])
            st, b = call(host + "/explore/conceptualschema", {"modelIds": [mid], "userPreferredLocale": "fi-FI"}, H)
            print("SKEEMA:", st)
            if st == 200:
                for ent in json.loads(b)["schemas"][0]["schema"]["Entities"]:
                    print("TAULU:", ent["Name"], "|", ", ".join(p["Name"] for p in ent.get("Properties", []))[:1500])
            raise SystemExit
