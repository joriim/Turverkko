"""Kokeilu: EURA 2021 -hanketietopalvelun Power BI -malli (upotustunnus, mallin rakenne).
Ajetaan työnkulussa Automaattihaku (kokeilu = true, skripti = kokeile_koneluettavat.py)."""
import json, urllib.request

UA = "Turverkko/1.0 (+https://github.com/joriim/Turverkko; avoin tutkimusaineisto)"
API = "https://wabi-north-europe-h-primary-api.analysis.windows.net"


def get(url, body=None, headers=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"User-Agent": UA, "Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


rep = get("https://eura2021.fi/reporting/tiepa/api/reports?language=fi&Hanketiedot")
tok, rid = rep["token"], rep["reportGroups"][0]["id"]
H = {"Authorization": "EmbedToken " + tok}
m = get(f"{API}/explore/reports/{rid}/modelsAndExploration?preferReadOnlySession=true", headers=H)
models = m.get("models", [])
print("MALLIT:", [(x.get("id"), x.get("dbName")) for x in models])
expl = m.get("exploration", {})
for s in expl.get("sections", [])[:12]:
    print("SIVU:", s.get("displayName"), "| visuaaleja", len(s.get("visualContainers", [])))
    for v in s.get("visualContainers", [])[:40]:
        try:
            c = json.loads(v.get("config", "{}"))
            sv = c.get("singleVisual", {})
            q = json.dumps(sv.get("prototypeQuery", {}), ensure_ascii=False)
            print("   ", sv.get("visualType"), q[:600])
        except Exception as e:
            print("   virhe", e)
if models:
    sch = get(f"{API}/explore/conceptualschema", {"modelIds": [models[0]["id"]], "userPreferredLocale": "fi-FI"}, H)
    for ent in sch["schemas"][0]["schema"]["Entities"]:
        print("TAULU:", ent["Name"], "|", ", ".join(p["Name"] for p in ent.get("Properties", []))[:1500])
