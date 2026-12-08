"""Rakennetesti: palauttavatko selvitetyt rajapinnat yhä odotetut kentät.
Ajetaan viikoittain ennen hakuja. Kirjoittaa tuloksen tiedostoon hakulahteet/automaattihaku/rajapinnat.md, joka näkyy
automaattihaun pull requestissa: jos kenttä puuttuu, haku on rikki, vaikka se ei kaatuisi."""
import base64, datetime, json, sys, urllib.parse, urllib.request
from pathlib import Path

UA = "Turverkko/1.0 (+https://github.com/joriim/Turverkko; avoin tutkimusaineisto)"
OUT = Path(__file__).resolve().parents[3] / "hakulahteet" / "automaattihaku" / "rajapinnat.md"


def req(url, body=None, headers=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                               headers={"User-Agent": UA, "Accept": "application/json", "Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(r, timeout=90) as f:
        return json.loads(f.read())


def esfondi():
    d = req("https://www.esfondi.lv/api/implemented-projects/implemented_projects_2021-2027/search?page=1&site=lv&max_depth=1")
    return d["data"][0], ["projektanosaukums", "kopsavilkums", "iesniedzejanosaukums", "kopejaisfinansejums", "sakumadatums", "url"]


def keep():
    d = req("https://keep.eu/api/search/projects/?page=1", {"search": {"list": ["peatland"], "type": None, "rawSearchString": "peatland"}})
    p = req(f"https://keep.eu/api/project/{d['results'][0]['id']}/")
    return {**d["results"][0], **p}, ["translations", "acronym", "partnerships", "total_budget", "start_date", "end_date"]


def maaseutu():
    d = req("https://maaseutuverkosto.fi/wp-json/wp/v2/projects?search=turve&per_page=1&_fields=id,link,title,acf")
    return {**d[0], **d[0]["acf"]}, ["link", "title", "hakijannimi", "julkinenKuvaus", "kokonaisrahoitus", "aloituspvm", "hakemustyyppiFi"]


def eura():
    rep = req("https://eura2021.fi/reporting/tiepa/api/reports?language=fi&Hanketiedot")
    g = rep["reportGroups"][0]
    cfg = json.loads(base64.b64decode(urllib.parse.unquote(g["embedUrl"].split("config=")[1]) + "=="))
    host = cfg["clusterUrl"].rstrip("/").lower()
    H = {"Authorization": "EmbedToken " + rep["token"], "X-PowerBI-HostEnv": "Embed for Customers"}
    m = req(f"{host}/explore/reports/{g['id']}/modelsAndExploration?preferReadOnlySession=true", headers=H)["models"][0]["id"]
    s = req(f"{host}/explore/conceptualschema", {"modelIds": [m], "userPreferredLocale": "fi-FI"}, H)
    ent = next(e for e in s["schemas"][0]["schema"]["Entities"] if e["Name"] == "hankehakemus")
    return {p["Name"]: 1 for p in ent["Properties"]}, ["koodi", "Hankkeen nimi", "Suunnitelman mukainen tiivistelmä hankkeen toteutuksesta",
                                                         "Toteuttajan nimi", "suunniteltu_rahoitus_yhteensa", "alkamispaivamaara"]


def kik():
    with urllib.request.urlopen(urllib.request.Request("https://kik.ee/sites/default/files/projects-cron/projects.xml", headers={"User-Agent": UA}), timeout=300) as f:
        head = f.read(200_000).decode("utf-8", "replace")
    return {k: 1 for k in ["Projekti_nimi", "Projekti_tutvustus", "Toetuse_saaja", "Rahastamise_aasta"] if f"<{k}>" in head}, \
        ["Projekti_nimi", "Projekti_tutvustus", "Toetuse_saaja", "Rahastamise_aasta"]


def main():
    lines = [f"# Rajapintojen rakennetesti {datetime.date.today().isoformat()}", "",
             "| Lähde | Tila | Puuttuvat kentät |", "|---|---|---|"]
    bad = 0
    for name, fn in [("5 EURA 2021", eura), ("14 ESfondi", esfondi), ("4 keep.eu", keep), ("6 Maaseuturahasto", maaseutu), ("11 KIK", kik)]:
        try:
            item, need = fn()
            miss = [k for k in need if k not in item]
            lines.append(f"| {name} | {'kunnossa' if not miss else 'MUUTTUNUT'} | {', '.join(miss)} |")
            bad += bool(miss)
        except Exception as e:  # noqa: BLE001
            lines.append(f"| {name} | EI VASTAA | {type(e).__name__}: {str(e)[:80]} |")
            bad += 1
    lines += ["", "DVS (20) on HTML-sivu; sen toiminta näkyy haun lokissa (hakusivujen ja hankkeiden määrä)."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"Rakennetesti: {bad} poikkeamaa", file=sys.stderr)


if __name__ == "__main__":
    main()
