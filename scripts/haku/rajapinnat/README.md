# Selvitetyt taustarajapinnat

Näiden lähteiden hakusivuilla ei ole dokumentoitua rajapintaa. Rajapinnat selvitettiin 7.–8.12.2026 avaamalla hakusivu selaimessa ja lukemalla sen verkkoliikenne (sama menetelmä kuin työkalussa [reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer)). Selvitys tehdään kerran; viikoittainen haku käyttää tavallisia HTTP-pyyntöjä ilman selainta ja kielimallia.

Kaikki rajapinnat ovat julkisia, eivät vaadi kirjautumista ja ovat samoja, joita hakusivu itse käyttää. Skriptit pitävät pyyntöjen välillä vähintään 1,5 sekunnin tauon, eivät kierrä estoja eivätkä tallenna henkilötietoja (yhteyshenkilöt, henkilökohtaisten apurahojen saajat).

Jos haku lakkaa toimimaan, `saavutettavuus.md` ja tämän kansion rakennetesti (`rakenne.py`) näyttävät, mikä kenttä tai osoite muuttui. Selvitys tehdään silloin uudelleen samalla tavalla.

| Lähde | Skripti | Rajapinta | Huomiot |
|---|---|---|---|
| 5 EURA 2021 | `eura2021.py` | Power BI: `eura2021.fi/reporting/tiepa/api/reports` antaa upotustunnuksen, klusterin `explore/reports/<id>/modelsAndExploration` mallin tunnisteen ja `explore/querydata` taulun `hankehakemus` rivit | Koko malli (noin 9 000 hanketta) kerralla, tiivistelmät mukana. Vastaus on Power BI:n tiivistetty DSR-muoto, jonka skripti purkaa |
| 14 ESfondi | `esfondi.py` | `GET esfondi.lv/api/implemented-projects/<kokoelma>/search?page=N&site=lv&max_depth=1` (Statamic) | Kokoelmat `implemented_projects_2021-2027` ja `implemented_projects`; 25 hanketta sivulla; ilman hakuehtoja kaikki hankkeet kuvauksineen. Palvelin hylkää yhteyksiä tiheillä pyynnöillä, siksi 4 s väli |
| 4 keep.eu | `keep.py` | `POST keep.eu/api/search/projects/?page=N`, runko `{"search": {"list": [sana], "type": null, "rawSearchString": sana}}`; `GET keep.eu/api/project/<id>/` | Hakusivun tila on URL:n `#search:`-osassa zlib-pakattuna JSONina, josta rungon muoto selvisi |
| 6 Maaseuturahasto | `maaseutuverkosto.py` | `GET maaseutuverkosto.fi/wp-json/wp/v2/projects?search=<sana>&per_page=100` (WordPress REST) | Rekisteri siirtyi maaseutu.fi:stä maaseutuverkosto.fi:hin; hankkeen kentät `acf`-objektissa |
| 3 LIFE | `life.py` | `POST webgate.ec.europa.eu/life/publicWebsite/api/rest/dissemination/search` (lomakemuoto: basicSearchText, page); hankesivu HTML | Ajetaan omalla ajokoneella: palvelin katkaisee GitHubin yhteydet |
| 20 DVS | `dvs.py` | HTML: projektihaku ilman hakuehtoja listaa kaikki hankkeet; sivutus- ja hankelinkeissä valmis `cHash` | Skripti seuraa sivun omia linkkejä, koska tarkistetta ei voi muodostaa itse |

Aiemmin selvitetyt koneluettavat lähteet (KIK:n XML, research.fi:n hakuindeksi, ETIS, valtioneuvoston julkaisut, CORDIS, OpenAIRE) on kuvattu skriptien alussa ja tiedostossa `hakulahteet/automaattihaku/README.md`.
