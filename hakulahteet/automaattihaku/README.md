# Automaattihaku

GitHub Actions -työnkulku [`automaattihaku.yml`](../../.github/workflows/automaattihaku.yml) hakee maanantaisin avoimista rajapinnoista uusia hankeehdokkaita ja avaa niistä pull requestin. Lähteet haetaan rinnakkain: jokaisella lähteellä on oma työnsä (enintään 10 yhtä aikaa), ja työ `kokoa` yhdistää tulokset, seuloo ne ja avaa PR:n. Yhden lähteen virhe tai aikakatkaisu ei estä muita. Ajon voi käynnistää myös käsin (Actions → Automaattihaku → Run workflow).

Tämän kansion tiedostot eivät tule aineistoon automaattisesti. Tuonti (`src/tuonti.py`) lukee vain kansion [`../tulokset/`](../tulokset/).

## Pull requestin salliminen

Työnkulku tarvitsee luvan avata pull request. Ota se käyttöön kerran: repon **Settings → Actions → General → Workflow permissions** → valitse **Allow GitHub Actions to create and approve pull requests** → Save. Ilman lupaa tulokset jäävät haaraan [`automaattihaku`](https://github.com/joriim/Turverkko/tree/automaattihaku/hakulahteet/automaattihaku), josta PR:n voi avata käsin.

## Tarkistus

Haun jälkeen työnkulku ajaa seulonnan (`scripts/haku/seulo.py --kirjaa`). PR:ssä on siksi vain seulan läpäisseet ehdokkaat, ja yhteenveto niistä on tiedostossa `ehdokkaat.md`.

1. Avaa PR:n `ehdokkaat.md` ja CSV-tiedostot. Rivit ovat samassa muodossa kuin [`../tuontipohja.csv`](../tuontipohja.csv).
2. Tarkista rajaus ([SCHEMA.md](../../SCHEMA.md#rajaus-rajaus)).
3. Horizon-hankkeet ovat usein monen maan konsortioita: maa on koordinaattorin maa, jos se on rajauksessa, muuten `EU`. Partnereista luetellaan vain rajauksen maiden osallistujat muodossa `Nimi (maa)`, ja aineistoon niistä tulee organisaatiosolmut.
4. OpenAIREn ja Förderkatalogin Saksan rivit: vain Niedersachsenin hankkeet (`DE-NI`) tulevat aineistoon.
5. Siirrä hyväksytyt rivit tiedostoon `../tulokset/<lähde>-<lähteen nimi>-<pvm>.csv` ja poista ne tämän kansion CSV-tiedostoista.
6. Lisää käsin hylkäämäsi rivit tiedostoon `kasitellyt.csv` (`paatos` = `hylätty käsin`, `peruste` lyhyesti) ja poista päivätyt CSV-tiedostot.
7. Aja `python scripts/build.py && python scripts/analyze.py && python scripts/site.py && python tests/tarkista_aineisto.py` ja yhdistä PR.

## Käsiteltyjen muisti (`kasitellyt.csv`)

Tiedostossa on jokainen ehdokas, joka on jo käsitelty: seulassa hylätyt (`hylätty seulassa`) ja ylläpitäjän hylkäämät (`hylätty käsin`). Haut jättävät pois rivit, joiden lähde ja nimi tai yksilöivä osoite on tiedostossa, joten sama ehdokas ei palaa joka viikko tarkistettavaksi. Sarakkeet: `lahde, hanke_nimi, paatos, peruste, pvm, url`.

- Jos seulan sääntöjä muutetaan ja vanhat hylkäykset halutaan arvioida uudelleen, poista tiedostosta kyseiset rivit (esimerkiksi kaikki, joiden peruste on "ei ole hankkeen ydin"). Ne palaavat seuraavaan ajoon.
- Seulan säännöt ovat skriptissä `scripts/haku/seulo.py`: turve- tai suosana hankkeen nimessä, vähintään kaksi eri ydintermiä kuvauksessa tai turvesana yhdessä ennallistamissanan kanssa. Pois jäävät ennen vuotta 2014 päättyneet hankkeet, pelkkä turpeen energiakäyttö ja julkaisut.

## Lähteet

| Lähde | Tapa | Tila |
|---|---|---|
| 22 OpenAIRE | [Graph API](https://graph.openaire.eu/docs/apis/graph-api/) ja Search API (osallistujat), ei avainta | käytössä: kansalliset rahoittajat FI, SE, EE, LV, IE, DE, hanke päättyy 2014 tai myöhemmin; Horizon (EC) haetaan CORDISista. Turvemaahankkeet ovat tiedoston alussa, muut maaperähankkeet sen jälkeen |
| 22 OpenAIRE, julkaisut | Graph API, haku hankkeen lyhenteellä | käytössä: ehdokkaat tiedostoon `julkaisut-<pvm>.csv`; hyväksytyt kansioon `../tulokset/julkaisut/` |
| ROR ja OpenAIRE, yhteisjulkaisut | ROR:n affiliaatiohaku, OpenAIRE-organisaation tuotokset | käytössä: `ror-<pvm>.csv` ja `yhteisjulkaisut-<pvm>.csv`; hyväksytyt tiedostoihin `../tulokset/verkosto/ror.csv` ja `../tulokset/verkosto/yhteisjulkaisut.csv` |
| 23 CORDIS | avoimet CSV-viennit (H2020, Horizon Europe), ei avainta | käytössä: hankkeet, joissa osallistuja rajauksen maista; Niedersachsen NUTS-koodista DE9 |
| 7 research.fi | portaalin hakuindeksi (Elasticsearch), ei avainta | käytössä: rahoituspäätökset 2014–, haku nimestä, kuvauksesta ja avainsanoista; `7-research-fi-<pvm>.csv`. Henkilöiden nimiä ei kirjata |
| 11 KIK | koko hankeluettelo XML-tiedostona (`projects.xml`) | käytössä: rahoitusvuodet 2014–, seulonta nimestä ja kuvauksesta (myös virolainen suo- ja turvesanasto); `11-kik-<pvm>.csv`. Url on KIK:n haku hankkeen nimellä |
| 30 Valtioneuvoston julkaisut | DSpace 7 -hakurajapinta | käytössä: julkaisut 2014–; `30-vn-julkaisut-<pvm>.csv`. Kirjataan selvityshankkeina tai julkaisuina |
| 33 ETIS | avoin rajapinta `www.etis.ee:2346/api/project/getitems` | käytössä: kaikki hankkeet sivuittain, rajaus paikallisesti; `33-etis-<pvm>.csv` |
| 1 Kohesio | estää GitHubin palvelimet (HTTP 403) | selainagentti omalla koneella |
| 10 SweCRIS | vientipääte `/v1/scp/export` (CSV), Vetenskapsrådetin julkinen avain tai oma `SWECRIS_TOKEN` | käytössä: hakusanat ruotsiksi ja englanniksi, rajaus paikallisesti; `10-swecris-<pvm>.csv`. Henkilöiden nimiä ei kirjata |
| 18 EPA Research | kaksi hakutaulukkoa, joissa kaikki hankkeet ovat yhdellä sivulla, ja hankesivut | käytössä: otsikon seulonta, tiivistelmä hankesivulta; `18-epa-<pvm>.csv` |
| 32 maainfo.ee | listasivu ja hankesivut (HTML) | käytössä: kaikki hankesivut, seulonta paikallisesti; `32-maainfo-<pvm>.csv` |
| 12 RTK | tuettujen hankkeiden Excel-taulukot pilvikansiosta (zip) | käytössä; `12-rtk-<pvm>.csv` |
| 19 Projektatlas Niedersachsen | kaikki hankkeet yhtenä JSON-tiedostona ja hankesivut | käytössä; `19-projektatlas-<pvm>.csv` |
| 21 Förderkatalog | pikahaku jokerimerkeillä ja CSV-vienti samassa istunnossa | käytössä; `21-foerderkatalog-<pvm>.csv`. Palvelin ei aina vastaa GitHubista |
| 4 keep.eu | avoimen datan rajapinta, vaatii avaimen | odottaa avainta (keep.support@interact.eu, salaisuus `KEEP_KEY`) |
| 3 LIFE | LIFE Public Databasen hakurajapinta ja hankesivut | käytössä omalla ajokoneella ([ajokone.md](ajokone.md)): palvelin katkaisee GitHubin yhteydet; `3-life-<pvm>.csv` |
| 2 EU CAP Network | toimintaryhmähaku estää palvelimen (403) | selvityksessä |
| 14 ESfondi | taustarajapinta (JSON), selvitetty verkkoliikenteestä | käytössä: kaikki hankkeet kuvauksineen; `14-esfondi-<pvm>.csv`. Palvelin hylkää tiheät pyynnöt, siksi 4 s väli |
| 5 EURA 2021 | Power BI -malli upotustunnuksella | käytössä: koko malli kerralla, tiivistelmät mukana; `5-eura2021-<pvm>.csv` |
| 4 keep.eu | taustarajapinta (JSON) | käytössä: hakusanat ja hankkeen tiedot kumppaneineen; `4-keep-<pvm>.csv` |
| 6 Maaseuturahasto | maaseutuverkosto.fi:n WordPress-rajapinta | käytössä: hakusanat, yritystuet pois; `6-maaseutu-<pvm>.csv` |
| 20 DVS | HTML-sivut, sivun omat linkit | käytössä: kaikki EIP-hankkeet; `20-dvs-<pvm>.csv` |
| 24 EURA 2014 | ei vastaa enää lainkaan (8.12.2026) | ei haettavissa |
| 26 Hiilestä kiinni, 28 MAKERA | mmm.fi estää GitHubin (403); sivut eivät auenneet myöskään selaimessa 8.12.2026 | selainagentti |
| muut | ei rajapintaa | selainagentti |

Lähteiden 4, 5, 6, 14 ja 20 rajapinnat selvitettiin hakusivujen verkkoliikenteestä 7.–8.12.2026: [rajapinnat/README.md](../../scripts/haku/rajapinnat/README.md).

Kaikkien lähteiden haku- ja automaatiotila: [`../lahteet.csv`](../lahteet.csv) ja taulukko [../README.md](../README.md#lähteet-yhdellä-silmäyksellä).

Ajantasainen saavutettavuus: [`saavutettavuus.md`](https://github.com/joriim/Turverkko/blob/automaattihaku/hakulahteet/automaattihaku/saavutettavuus.md) (haarassa `automaattihaku`, päivittyy jokaisella ajolla).
