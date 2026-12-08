"""EURA 2021 -haku (lähde 5): Suomen alue- ja rakennepolitiikan hankkeet 2021–2027 (EAKR, ESR+, JTF).

Hanketietopalvelu on julkinen Power BI -raportti. Rajapinta selvitettiin 7.12.2026 (scripts/haku/rajapinnat/eura2021.md):
1. https://eura2021.fi/reporting/tiepa/api/reports antaa kenelle tahansa raportin upotustunnuksen (EmbedToken),
2. Power BI -klusterin explore/reports/<id>/modelsAndExploration antaa mallin tunnisteen,
3. explore/querydata palauttaa taulun hankehakemus rivit (nimi, tiivistelmä, toteuttaja, rahoitus, päivämäärät).
Skripti hakee kaikki hankkeet ja seuloo nimen ja suunnitelman mukaisen tiivistelmän yhteisellä rajauksella.
Selaimen haku vaatii jokaisen osuman rastimisen käsin; tämä korvaa sen.
Tulos: hakulahteet/automaattihaku/5-eura2021-<pvm>.csv tarkistettavaksi. Ei muuta aineistoa.
"""
import base64, datetime, json, re, sys, urllib.parse, urllib.request
from yhteinen import SCOPE, EXCLUDE, fold, known, write, UA

REPORTS = "https://eura2021.fi/reporting/tiepa/api/reports?language=fi&Hanketiedot"
COLS = ["koodi", "Hankkeen nimi", "alkamispaivamaara", "paattymispaivamaara", "Toteuttajan nimi",
        "Suunnitelman mukainen tiivistelmä hankkeen toteutuksesta", "suunniteltu_rahoitus_yhteensa",
        "suunniteltu_eu_ja_valtion_rahoitus", "EU-osuusprosentti", "ryhmahanketunnus", "Toteutuspaikan toimipaikka"]
DIMS = [("r", "to_raportointi tiepa_dim_rahasto", "Rahasto"), ("v", "to_raportointi tiepa_dim_viranomainen", "Rahoittava viranomainen")]
# Oikeudenmukaisen siirtymän (JTF) hankkeiden tiivistelmissä mainitaan turve lähes aina taustana ("turpeen energiakäytön
# vähentäminen"), joten pelkkä turve-sana ei riitä: vaaditaan maankäyttöön viittaava sana nimessä tai kaksi eri sanaa tiivistelmässä.
STRONG = re.compile(r"turvetuotantoalue|turvetuotannosta poistu|suonpohj|turvekentt|turvemai|turvepel|ennallist|kosteik|"
                    r"rahkasammal|suometsä|ojitet|turpeen korva|kasvuturve|kuiviketurve|kosteikkoviljel|paludikult|"
                    r"maaperän hiil|hiilinielu|hiilivarasto|vesienhallin|valuma-alue|jälkikäyt|peatland|rewetting|torvmark", re.I)
WEAK_ONLY = re.compile(r"turpeen energiakäyt|energiaturve|turve-energia|turpeen poltto|turvealan työntekijä|turvealalta", re.I)
FUND = {"EAKR": "EAKR", "ESR+": "ESR+", "JTF": "JTF", "OKTR": "JTF"}


def call(url, body=None, headers=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"User-Agent": UA, "Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def dsr_rows(resp):
    """Purkaa Power BI:n tiivistetyn DSR-vastauksen riveiksi (sarakkeiden toisto- ja tyhjäbittikartat, arvosanakirjat)."""
    out, restart = [], None
    for res in resp["results"]:
        data = res["result"]["data"]
        ds = data["dsr"]["DS"][0]
        dicts = ds.get("ValueDicts", {})
        restart = ds.get("RT")
        schema, prev = None, []
        for ph in ds["PH"]:
            for row in ph.get("DM0", []):
                if "S" in row:
                    schema = row["S"]
                    prev = [None] * len(schema)
                vals, c = [], list(row.get("C", []))
                rep, nul = row.get("R", 0), row.get("Ø", 0)
                for i, col in enumerate(schema):
                    if rep >> i & 1:
                        v = prev[i]
                    elif nul >> i & 1:
                        v = None
                    else:
                        v = c.pop(0) if c else None
                        if v is not None and col.get("DN") and isinstance(v, int):
                            v = dicts[col["DN"]][v]
                    vals.append(v)
                prev = vals
                out.append(vals)
    return out, restart


def main():
    today = datetime.date.today().isoformat()
    urls, names = known()
    rep = call(REPORTS)
    g = rep["reportGroups"][0]
    cfg = json.loads(base64.b64decode(urllib.parse.unquote(g["embedUrl"].split("config=")[1]) + "=="))
    host = cfg["clusterUrl"].rstrip("/").lower()
    H = {"Authorization": "EmbedToken " + rep["token"], "X-PowerBI-HostEnv": "Embed for Customers"}
    mid = call(f"{host}/explore/reports/{g['id']}/modelsAndExploration?preferReadOnlySession=true", headers=H)["models"][0]["id"]
    select = [{"Column": {"Expression": {"SourceRef": {"Source": "h"}}, "Property": c}, "Name": "h." + c} for c in COLS]
    select += [{"Column": {"Expression": {"SourceRef": {"Source": a}}, "Property": p}, "Name": f"{a}.{p}"} for a, _, p in DIMS]
    frm = [{"Name": "h", "Entity": "hankehakemus", "Type": 0}] + [{"Name": a, "Entity": e, "Type": 0} for a, e, _ in DIMS]
    rows, restart = [], None
    for _ in range(50):
        window = {"Count": 5000, **({"RestartTokens": restart} if restart else {})}
        body = {"version": "1.0.0", "modelId": mid, "cancelQueries": [], "queries": [{"Query": {"Commands": [{"SemanticQueryDataShapeCommand": {
            "Query": {"Version": 2, "From": frm, "Select": select},
            "Binding": {"Primary": {"Groupings": [{"Projections": list(range(len(select)))}]},
                        "DataReduction": {"DataVolume": 4, "Primary": {"Window": window}}, "Version": 1}}}]},
            "ApplicationContext": {"DatasetId": g.get("datasetId"), "Sources": [{"ReportId": g["id"]}]}}]}
        part, restart = dsr_rows(call(f"{host}/explore/querydata?synchronous=true", body, H))
        rows += part
        if not restart or not part:
            break
    names_idx = {n: i for i, n in enumerate(COLS + [p for _, _, p in DIMS])}
    out, seen = [], set()
    for r in rows:
        v = lambda k: r[names_idx[k]] if names_idx[k] < len(r) and r[names_idx[k]] is not None else ""
        name, summ, code = str(v("Hankkeen nimi")).strip(), str(v("Suunnitelman mukainen tiivistelmä hankkeen toteutuksesta")), str(v("koodi"))
        if code in seen:
            continue
        seen.add(code)
        blob = name + " " + summ
        strong = {m.group(0).lower()[:8] for m in STRONG.finditer(summ)}
        if not (STRONG.search(name) or len(strong) >= 2 or SCOPE.search(name)) or EXCLUDE.search(blob):
            continue
        url = f"https://eura2021.fi/hanketietopalvelu?koodi={code}"
        if url in urls or fold(name) in names:
            continue
        date = lambda x: datetime.datetime.utcfromtimestamp(x / 1000).date().isoformat() if isinstance(x, (int, float)) else str(x)[:10]
        group = str(v("ryhmahanketunnus"))
        out.append(dict(
            lahde="5", haettu=today, hakusana="automaattihaku: EURA 2021 Power BI -malli, nimi ja tiivistelmä", hanke_nimi=name, lyhenne=code,
            maa="FI", alue=str(v("Toteutuspaikan toimipaikka")), rahasto=FUND.get(str(v("Rahasto")), str(v("Rahasto"))), ohjelmakausi="2021-2027",
            alku=date(v("alkamispaivamaara")) if v("alkamispaivamaara") else "", loppu=date(v("paattymispaivamaara")) if v("paattymispaivamaara") else "",
            toteuttaja=str(v("Toteuttajan nimi")), partnerit="", budjetti_eur=str(v("suunniteltu_rahoitus_yhteensa")),
            eu_osuus_eur="", kuvaus=(summ[:1750] + f" Rahoittaja: {v('Rahoittava viranomainen')}; EU- ja valtion rahoitus {v('suunniteltu_eu_ja_valtion_rahoitus')} €."
                                     + (f" Ryhmähanke {group}." if group else ""))[:2000], tuotokset="", url=url))
    out.sort(key=lambda r: (r["alku"], r["hanke_nimi"]))
    print(f"EURA 2021: {len(seen)} hanketta mallissa, {len(out)} uutta rajaukseen osuvaa", file=sys.stderr)
    write(f"5-eura2021-{today}.csv", out)


if __name__ == "__main__":
    main()
