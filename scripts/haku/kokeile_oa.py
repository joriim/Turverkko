"""Kokeilu: EU CAP Networkin hankelistaus ilman hakuparametreja, valtioneuvosto.fi:n Hiilestä kiinni -tiedotteet, EMRA:n latauslinkki."""
import re, urllib.error, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Turverkko/1.0 (+https://github.com/joriim/Turverkko)"
def req(u, n=3_000_000):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "en"}), timeout=60)
        return r.status, r.read(n).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read(800).decode("utf-8", "replace")
    except Exception as e:
        return None, f"{type(e).__name__} {e}"
def txt(b): return re.sub(r"\s+", " ", re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", b, flags=re.S))
C = "https://eu-cap-network.ec.europa.eu/projects/"
for u in [C + "search_en", C + "search_en?page=3", C + "search_en?fulltext=peatland", C + "search_en?search_api_fulltext=peatland",
          C + "search_en?f%5B0%5D=country%3A372", C + "search_en?f%5B0%5D=project_type%3Aoperational_group_project&page=1",
          "https://eu-cap-network.ec.europa.eu/sitemap.xml", "https://eu-cap-network.ec.europa.eu/sitemap.xml?page=1"]:
    st, b = req(u)
    links = list(dict.fromkeys(re.findall(r'href="(/projects/[a-z0-9][^"?#]{12,})_en"', b)))
    print(f"\nCAP {u[len(C)-9:]} {st} {len(b)} hankelinkkejä {len(links)} {links[:3]}")
    print("   tuloksia:", re.findall(r"(\d[\d ,.]*)\s*results", b)[:2], "| facetit:", sorted(set(re.findall(r'[?&;](f%5B\d%5D=[a-z_]+%3A[^"&]{1,40})', b)))[:12], "| loc:", re.findall(r"<loc>([^<]+)</loc>", b)[:4], len(re.findall(r"<loc>", b)))
st, b = req(C + "search_en?page=3")
i = b.find('class="ecl-content-item'); print("CAP kortti:", b[i:i+1800].replace("\n", " ") if i > 0 else txt(b)[:500])
links = list(dict.fromkeys(re.findall(r'href="(/projects/[a-z0-9][^"?#]{12,}_en)"', b)))
if links:
    st, d = req("https://eu-cap-network.ec.europa.eu" + links[0]); i = d.find("<main"); print("CAP detalji", st, txt(d[i:])[:2500])
V = "https://valtioneuvosto.fi/-/1410837/"
for s in ["kaytannonlaheisilla-kehittamistoimilla-kohti-ilmastokestavaa-maankayttoa",
          "mmm-rahoittaa-19-uutta-hiilesta-kiinni-kehittamishanketta-yhteensa-7-3-miljoonalla-eurolla-yli-sadan-hankkeen-kokonaisuus-edistaa-maankayttosektorin-ilmastotyota",
          "uusille-hiilesta-kiinni-tutkimus-ja-innovaatio-hankkeille-yhteensa-viiden-miljoonan-euron-rahoitus",
          "hiilesta-kiinni-tutkimus-ja-innovaatio-ohjelman-ensimmaisista-hankkeista-paatokset-10-hankkeelle-yhteensa-10-7-miljoonaa-euroa",
          "mmm-on-myontanyt-rahoituksen-13-hankkeelle-jotka-vievat-kaytantoon-hiilesta-kiinni-kokonaisuudessa-tuotettua-ilmasto-osaamista-ja-tietoa"]:
    st, b = req(V + s); i = b.find("<main"); t = txt(b[i:] if i > 0 else b)
    print(f"\nVN {s[:50]} {st} {len(b)} li-kohtia {b.count('<li>')} | pdf/xlsx:", re.findall(r'href="([^"]+\.(?:pdf|xlsx?)[^"]*)"', b)[:6])
    print("   ", t[:300], "...", t[1200:6500])
st, b = req("https://www.emra.ie/eu-jtf/beneficiaries/")
i = b.find("Click to download"); print("\nEMRA:", b[max(0, i-1500):i+300].replace("\n", " ") if i > 0 else "ei latauslinkkiä")
