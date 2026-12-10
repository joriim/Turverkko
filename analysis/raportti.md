# Yhteysanalyysi

_Generoitu skriptillä `scripts/analyze.py`. Älä muokkaa käsin._

## Yhteenveto

- Toimijoita yhteistyöverkossa: **985**, vahvistettuja yhteistyösärmiä **942** (lisäksi 3 vahvistamatonta, jotka eivät ole mukana saarekkeissa eikä keskeisyydessä).
- Erillisiä yhteistyösaarekkeita: **174**, joista **37** sisältää vähintään kaksi hanketta tai keskusta (loput ovat yksittäisiä hankkeita toteuttajineen). Suurin kattaa 547 toimijaa.
- Usean maan saarekkeita: **6**. Maiden välisiä vahvistettuja yhteistyösärmiä: **74**.
- Yhteisjulkaisut mukaan lukien (organisaatioiden yhteiset turvemaa- ja maaperäjulkaisut, OpenAIRE): yhteisjulkaisusärmiä **97**, joista maiden välisiä **54**; saarekkeita **170**, joista usean maan **4**. Päällekkäisyysparien yhteys lasketaan tässä verkossa.
- Sisällöltään samankaltaisia hankepareja (tekstin samankaltaisuus ≥ 0.2, 532 vertailtavaa hanketta): **1687**. Niistä
  - rinnakkaisia ilman yhteyttä (sama maa, samaan aikaan, ei yhteistä toimijaa eikä polkua ≤ 3); kohdekohtaisissa toteutushankkeissa tämä on usein tarkoituksellista, menetelmä- ja suunnitteluhankkeissa se viittaa päällekkäiseen työhön: **244**
  - peräkkäisiä samassa maassa ilman yhteyttä: **453**
  - puuttuvia maiden välisiä yhteyksiä: **21**
  - yhteydessä olevia (yhteinen toimija tai lyhyt polku): **615**
  - saman hankekokonaisuuden osia: **7**
  - pareja, joissa toisen hankkeen toimija ei ole tiedossa (esim. henkilökohtainen apuraha), joten yhteyttä ei voi arvioida: **347**
- Todennäköisiä kaksoiskappaleita eri lähteistä (sama maa ja vuodet, yhteinen toimija tai samankaltainen teksti): **0**. Ne tarkistetaan: todelliset kaksoiskappaleet yhdistetään `src/tuonti.py`:n `MATCH_EXISTING`-listalla, ja erillisiksi todetut parit kirjataan perusteluineen `scripts/analyze.py`:n `NOT_DUPLICATE`-listaan (`analysis/kaksoisehdokkaat.csv`).

## Ennallistetut hehtaarit

Hehtaaritieto on **24** hankkeella. Ennallistavien toimenpiteiden (ennallistaminen, vettäminen, kosteikko) tavoitteita on yhteensä **6 177 ha** ja raportoitua toteumaa **96 ha**. Jo päättyneiden hankkeiden tavoitteita, joiden toteumaa lähde ei raportoi, on 2 260 ha.

Hehtaarit on kirjattu käsin lainauksineen tiedostoon `hakulahteet/tulokset/hehtaarit/hehtaarit.csv`. Inventoinnit, suunnitelmat, metsitys ja muu pinta-ala näytetään erikseen, eikä niitä lasketa ennallistettuihin.

| Maa | Hankkeita | Tavoite ha | Toteuma ha | Päättyneiden tavoite ha |
|---|---|---|---|---|
| DE-NI | 4 | 255 | 0 | 255 |
| EE | 1 | 2000 | 0 | 2000 |
| FI | 14 | 1422 | 1 | 5 |
| IE | 2 | 0 | 95 | 0 |
| LV | 2 | 1500 | 0 | 0 |
| SE | 1 | 1000 | 0 | 0 |

### Hinta hehtaaria kohden toimenpiteittäin

Budjetti jaettuna hankkeen ennallistavalla hehtaaritavoitteella (tai toteumalla, jos tavoitetta ei ole). Mukana vain hankkeet, joissa hehtaarit ovat päätuotos; pilotit ja kehityshankkeet näkyvät hanketaulukossa mutta eivät mediaaneissa. Budjetti sisältää usein myös suunnittelun, maanhankinnan, seurannan ja viestinnän, joten luku on hankkeen hinta hehtaaria kohden, ei ennallistamistyön yksikköhinta. Summat ovat nimellisiä euroja.

| Toimenpide | Hankkeita | Mediaani €/ha | Kvartiiliväli €/ha | Vaihteluväli €/ha | Painotettu €/ha (Σ€ / Σha) |
|---|---|---|---|---|---|
| ennallistaminen | 11 | 2 289 | 1 766–4 304 | 1 040–38 877 | 2 984 |
| kosteikko | 2 | 3 631 | 3 284–3 978 | 2 936–4 326 | 3 738 |
| vettäminen | 2 | 22 160 | 11 425–32 896 | 689–43 632 | 1 531 |

| Toimenpide · maa | Hankkeita | Mediaani €/ha | Painotettu €/ha |
|---|---|---|---|
| ennallistaminen · DE-NI | 2 | 28 216 | 23 826 |
| ennallistaminen · EE | 1 | 1 631 | 1 631 |
| ennallistaminen · FI | 6 | 1 986 | 1 645 |
| ennallistaminen · LV | 1 | 4 706 | 4 706 |
| ennallistaminen · SE | 1 | 2 696 | 2 696 |
| kosteikko · FI | 2 | 3 631 | 3 738 |
| vettäminen · DE-NI | 2 | 22 160 | 1 531 |

| Hanke | Maa | Toimenpide | € | ha | €/ha | Vertailukelpoinen |
|---|---|---|---|---|---|---|
| K-FI-cb20 Restoration of the Western Valkeasuo Mire | FI | ennallistaminen | 72 800 | 70 (tavoite) | 1 040 | kyllä |
| K-FI-e290 Restoration and water protection project of S | FI | ennallistaminen | 923 512 | 750 (tavoite) | 1 231 | kyllä |
| EE-02 Jääkturvealueiden korjaaminen (mm. Laiuse) | EE | ennallistaminen | 3 262 985 | 2 000 (tavoite) | 1 631 | kyllä |
| K-FI-06b9 Suokeidas - From peat production to diverse w | FI | ennallistaminen | 380 145 | 200 (tavoite) | 1 901 | kyllä |
| K-FI-b095 Aarreaitta - Restoring the Kanasuo peat extra | FI | ennallistaminen | 287 815 | 139 (tavoite) | 2 071 | kyllä |
| K-FI-2fcc Heinäpuro restoration project | FI | ennallistaminen | 41 210 | 18 (tavoite) | 2 289 | kyllä |
| K-SE-dbb8 Myrrestaurering i Norrbottens län (MyreN) – s | SE | ennallistaminen | 2 696 225 | 1 000 (tavoite) | 2 696 | kyllä |
| K-FI-6978 Peat Bogs to Wetlands | FI | ennallistaminen | 397 904 | 102 (tavoite) | 3 901 | kyllä |
| K-LV-cbb2 Restoration of bog ecosystems in SACs | LV | ennallistaminen | 7 058 824 | 1 500 (tavoite) | 4 706 | kyllä |
| K-DE-NI-3ac3 Rewetting of the hill moor in the forest town | DE-NI | ennallistaminen | 1 263 983 | 72 (tavoite) | 17 555 | kyllä |
| K-DE-NI-6f11 Rewetting of the slope moor Friedrichshäuser  | DE-NI | ennallistaminen | 1 166 300 | 30 (tavoite) | 38 877 | kyllä |
| K-FI-0ac6 Value from the carbon market for the next lan | FI | ennallistaminen | 788 547 | 8 (tavoite) | 98 568 | ei: Kehityshanke (hiilimarkkina); hehtaarit ovat pieni osa tuotoksista |
| K-FI-665a Transforming peat production areas in North O | FI | kosteikko | 161 484 | 55 (tavoite) | 2 936 | kyllä |
| K-FI-9cd5 Restoration of peat production areas in North | FI | kosteikko | 324 432 | 75 (tavoite) | 4 326 | kyllä |
| K-DE-NI-0e2b Rewetting Sauerbach | DE-NI | vettäminen | 103 403 | 150 (tavoite) | 689 | kyllä |
| IE-01 Farm Carbon – tulosperusteiset maksut turvema | IE | vettäminen | 1 147 000 | 95 (toteuma) | 12 074 | ei: EIP-kehityshanke; budjetti kattaa tulosperusteiset maksut, neuvonnan ja seurannan 23 tilalla |
| K-DE-NI-61e6 Wetting area at Westerbeck | DE-NI | vettäminen | 130 895 | 3 (tavoite) | 43 632 | kyllä |
| K-FI-3bb2 The restoration and sustainable further use o | FI | vettäminen | 220 269 | 5 (tavoite) | 44 054 | ei: Tutkimus- ja kehityspilotti; 5 ha koealue |


## Maiden väliset yhteydet

- DE-NI–EU: 10 (lähteellä vahvistettu)
- DE-NI–IE: 2 (lähteellä vahvistettu)
- DE-NI–SE: 2 (lähteellä vahvistettu)
- DE–DE-NI: 4 (lähteellä vahvistettu)
- EE–EU: 4 (lähteellä vahvistettu)
- EE–FI: 3 (lähteellä vahvistettu)
- EE–LV: 3 (lähteellä vahvistettu)
- EU–FI: 24 (lähteellä vahvistettu)
- EU–IE: 3 (lähteellä vahvistettu)
- EU–LV: 6 (lähteellä vahvistettu)
- EU–SE: 2 (lähteellä vahvistettu)
- FI–IE: 3 (lähteellä vahvistettu)
- FI–LV: 3 (lähteellä vahvistettu)
- FI–SE: 5 (lähteellä vahvistettu)
- FI–IE: 3 (kumppani vahvistamatta)

## Välittäjäorganisaatiot (välityskeskeisyys)

| Organisaatio | Maa | Hankkeita | Keskuksia | Välityskeskeisyys |
|---|---|---|---|---|
| Luonnonvarakeskus (Luke) | FI | 58 | 2 | 0.1222 |
| Tartu Ülikool | EE | 42 | 0 | 0.0728 |
| Teagasc | IE | 7 | 0 | 0.0588 |
| LSFRI Silava | LV | 15 | 1 | 0.0511 |
| Eesti Maaülikool | EE | 36 | 0 | 0.0376 |
| Ilmatieteen laitos | FI | 21 | 2 | 0.0365 |
| Metsähallitus | FI | 7 | 0 | 0.0322 |
| Latvian yliopisto | LV | 10 | 1 | 0.0289 |
| Itä-Suomen yliopisto | FI | 29 | 1 | 0.0281 |
| Latvia University of Life Sciences and Technologies | LV | 4 | 1 | 0.0261 |

## Osaamiskeskusten yhteiset organisaatiot

- H-FI ↔ H-FI-AKA: hy, il
- H-IE-GAL ↔ H-IE-LIFE: galway

## Päällekkäisyyden menetelmä

Hankkeiden nimi, kuvaus ja tuotokset verrataan TF-IDF-painotettuina. Monikielinen käsitesanasto yhdistää saman asian eri kielillä (esim. turve, peat, torv, kūdra, Torf). Samankaltaisuus on kosini väliltä 0–1. Kynnys on valittu tarkastelemalla pareja käsin, joten alla on tulokset usealla kynnyksellä. Eri kielillä kuvatut ja eri maiden hankkeet saavat järjestelmällisesti matalampia arvoja, koska paikannimet ja kielikohtaiset sanat eivät osu yhteen.

Lähdeaineiston kuvaukset ovat lyhyitä (keskimäärin noin 200 merkkiä), mikä heikentää erottelukykyä. Tulokset ovat ehdokkaita tarkistettavaksi, eivät todettuja päällekkäisyyksiä.

| Kynnys | Pareja | saman kokonaisuuden osat | rinnakkainen ilman yhteyttä | peräkkäiset samassa maassa | puuttuva yhteys | yhteydessä | toimija ei tiedossa |
|---|---|---|---|---|---|---|---|
| 0.15 | 2864 | 12 | 553 | 757 | 106 | 906 | 530 |
| 0.2 | 1687 | 7 | 244 | 453 | 21 | 615 | 347 |
| 0.25 | 1159 | 5 | 123 | 326 | 3 | 414 | 288 |
| 0.3 | 732 | 4 | 66 | 174 | 1 | 257 | 230 |
| 0.35 | 469 | 4 | 43 | 73 | 0 | 158 | 191 |
| 0.4 | 383 | 4 | 28 | 54 | 0 | 120 | 177 |

## Rinnakkainen ilman yhteyttä (15 samankaltaisinta)

_sama maa, samaan aikaan, ei yhteistä toimijaa eikä yhteistyöpolkua. Voi olla tarkoituksellista (eri kohteet) tai päällekkäistä työtä (sama menetelmä tai suunnittelu kahteen kertaan)._

| A | B | Samankaltaisuus | Yhteiset käsitteet ja sanat | Samaan aikaan |
|---|---|---|---|---|
| A-FI-1fc3 ECO-WADE - carbon and groundwater dynamics in Euro | A-FI-2fd2 MiDiPeat - peat microbial diversity and carbon dyn | 0.822 | euroopp, yhteish, akatemi, suomen, dynamic, europea | kyllä |
| M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | M-FI-f232 Suunnitteluhanke TURPO – turvekasvualustojen hiile | 0.646 | kaakkoi, msr, rahasto, elinvoi, suomen, suo | kyllä |
| M-FI-361d Ilmastokestävää metsänhoitoa Kainuuseen | M-FI-82f3 Kaliumilla turvemaat tuottamaan (KaTu) | 0.634 | msr, rahasto, pohjois, elinvoi, suomen, suo | ? |
| M-FI-361d Ilmastokestävää metsänhoitoa Kainuuseen | M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | 0.598 | msr, rahasto, elinvoi, suomen, ilmasto, suo | kyllä |
| M-FI-361d Ilmastokestävää metsänhoitoa Kainuuseen | M-FI-ebaa Turvemaiden viljanviljelyssä syntyvä ilmasto- ja v | 0.578 | msr, rahasto, pohjois, elinvoi, suomen, ilmasto | kyllä |
| M-FI-82f3 Kaliumilla turvemaat tuottamaan (KaTu) | M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | 0.557 | msr, rahasto, elinvoi, suomen, suo, turvema | ? |
| M-FI-0c06 Suometsien puunkorjuun uudet tuulet | M-FI-82f3 Kaliumilla turvemaat tuottamaan (KaTu) | 0.554 | msr, rahasto, pohjois, elinvoi, suomen, suo | ? |
| A-FI-c64f Sphagnum mosses as ecosystem engineers in transiti | A-FI-d1fe Suomen soiden karhukaiset bioindikaattorina soiden | 0.544 | koneen, saatio, vaitost, suo, rahoitt | kyllä |
| M-FI-82f3 Kaliumilla turvemaat tuottamaan (KaTu) | M-FI-ebaa Turvemaiden viljanviljelyssä syntyvä ilmasto- ja v | 0.537 | msr, rahasto, pohjois, elinvoi, suomen, suo | ? |
| K-DE-NI-6f11 Rewetting of the slope moor Friedrichshäuser Bruch | K-DE-NI-c57b Rewetting of the hill moor at the forest town of W | 0.525 | hill, trenche, removin, moor, drainag, verschl | kyllä |
| R-FI-0502 Biomassojen viljely ja kuivike- ja kasvuturvetta k | R-FI-3f2a Biomassojen viljely ja kuivike- ja kasvuturvetta k | 0.505 | kasvutu, biomass, muuteta, hamk, biokasv, tuotant | kyllä |
| V-EE-5816 Süsinikubilanss kuuse-kase segametsade vanusereas | V-EE-df6e Soode ökoloogilise funktsionaalsuse tagamiseks vaj | 0.502 | kik, rahoitu, viron, lopetat, kansall, nro | kyllä |
| V-EE-0b09 Soode ökoloogilise funktsionaalsuse tagamiseks vaj | V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | 0.489 | kik, rahoitu, viron, lopetat, kansall, nro | kyllä |
| M-FI-0c06 Suometsien puunkorjuun uudet tuulet | M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | 0.486 | msr, rahasto, elinvoi, suomen, suo | kyllä |
| M-FI-0c06 Suometsien puunkorjuun uudet tuulet | M-FI-ebaa Turvemaiden viljanviljelyssä syntyvä ilmasto- ja v | 0.476 | msr, rahasto, pohjois, elinvoi, suomen, suo | kyllä |

## Puuttuva yhteys (15 samankaltaisinta)

_eri maat, ei yhteistyöpolkua._

| A | B | Samankaltaisuus | Yhteiset käsitteet ja sanat | Samaan aikaan |
|---|---|---|---|---|
| L-EU-9184 Multi-stakeholder Landscape and Technical Innovati | L-EU-9ecc Scaling Up PEatland Restoration in EUrope | 0.32 | eurosit, ghg, verenig, ochrony, beheer, annuall | kyllä |
| I-DE-NI-1d0c Blue Transition – How to make my region climate re | I-EU-598e Care-Peat – Carbon loss reduction from peatlands:  | 0.292 | france, univers, netherl, recherc, rennes, geologi | ? |
| L-LV-6382 Restoring EU priority grasslands and promoting the | L-SE-0893 Restoration of habitats rich in trees and shrubs | 0.256 | grassla, urgent, rich, habitat, fragmen, require | kyllä |
| L-IE-f155 Restoring Active Raised Bog in Ireland's SAC Netwo | L-LV-2005 Conservation and Management of Priority Wetland Ha | 0.238 | raised, bogs, active, now, nat, drainag | kyllä |
| I-EU-598e Care-Peat – Carbon loss reduction from peatlands:  | K-EU-48f5 Carbon Connects | 0.237 | united, kingdom, netherl, univers, trust, france | ? |
| L-FI-ea10 Restoring the hydrological integrity of wetland ha | L-SE-350f Restoration of EU Redlisted Annex I habitats, depe | 0.237 | most, origina, last, remains, habitat, serious | kyllä |
| LV-03 Ilmastopolitiikkaan sovitetut ratkaisut nostetuill | N-DE-NI-8050 Monitoring in Moorflächen – MoniMoor | 0.235 | paludik, paludikulttuuri, turve | ei |
| LV-03 Ilmastopolitiikkaan sovitetut ratkaisut nostetuill | NI-02 Produktketten aus Niedermoorbiomasse (paludikulttu | 0.233 | paludik, paludikulttuuri, turve | kyllä |
| K-DE-NI-9d56 Planning for the renaturation of the Steinmoor | K-FI-6c73 Konttisuo restoration plan | 0.228 | plan, norther, restora, suunnittelu, luonto, ennallistaminen | ei |
| L-EU-d0c3 Reduction of CO2 emissions by restoring degraded p | L-LV-8d1e Sustainable and responsible management and re-use  | 0.228 | stored, accordi, carbon, least, degrada, ccm | kyllä |
| A-EU-10ff REWET - REstoration of WETlands to minimise emissi | H-IE-9561 PALUdiculture large-Scale DEMOnstrationS | 0.223 | europe, social, models, range, provide, horizon | kyllä |
| L-EU-9ecc Scaling Up PEatland Restoration in EUrope | L-EU-d0c3 Reduction of CO2 emissions by restoring degraded p | 0.223 | saksan, km2, estimat, degrade, nabu, koordin | ei |
| L-LV-2005 Conservation and Management of Priority Wetland Ha | L-SE-0893 Restoration of habitats rich in trees and shrubs | 0.219 | now, life13, negativ, highly, particu, nat | kyllä |
| L-FI-ea10 Restoring the hydrological integrity of wetland ha | L-SE-1410 Improving connectivity, hydrology, habitats and wa | 0.215 | ditches, souther, habitat, quality, intensi, species | ei |
| L-EE-89f5 Conservation and restoration of Mire Habitats | L-IE-f155 Restoring Active Raised Bog in Ireland's SAC Netwo | 0.212 | raised, active, bogs, life14, status, bog | kyllä |

## Peräkkäiset samassa maassa (15 samankaltaisinta)

_sama maa, eri aikaan, ei yhteistä toimijaa eikä polkua (toisto tai jatko ilman yhteyttä)._

| A | B | Samankaltaisuus | Yhteiset käsitteet ja sanat | Samaan aikaan |
|---|---|---|---|---|
| A-FI-1fc3 ECO-WADE - carbon and groundwater dynamics in Euro | A-FI-5ced PRENIC - peatland rewetting in nitrogen-contaminat | 0.73 | euroopp, yhteish, akatemi, suomen, suo, rahoitt | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-4eb4 Süsinikubilanss palumännikute vanusereas | 0.703 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-b287 Hall-lepikud Eesti metsade süsinikubilansis | 0.698 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-a38b Kuivendamise mõju viljakate soometsade süsinikubil | 0.683 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d14 Süsinikubilanss viljakate kuusikute vanusereas | V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | 0.676 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | V-EE-4eb4 Süsinikubilanss palumännikute vanusereas | 0.669 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-d59e Kasvukoha süsinikubilansi dünaamika lageraie järgs | 0.665 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4eb4 Süsinikubilanss palumännikute vanusereas | V-EE-f93f Reduction of CO2 emissions by restoring degraded p | 0.66 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | V-EE-a38b Kuivendamise mõju viljakate soometsade süsinikubil | 0.65 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d14 Süsinikubilanss viljakate kuusikute vanusereas | V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | 0.644 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-a38b Kuivendamise mõju viljakate soometsade süsinikubil | V-EE-f93f Reduction of CO2 emissions by restoring degraded p | 0.641 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | V-EE-b287 Hall-lepikud Eesti metsade süsinikubilansis | 0.64 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-5816 Süsinikubilanss kuuse-kase segametsade vanusereas | 0.64 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d14 Süsinikubilanss viljakate kuusikute vanusereas | V-EE-f93f Reduction of CO2 emissions by restoring degraded p | 0.634 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | V-EE-d59e Kasvukoha süsinikubilansi dünaamika lageraie järgs | 0.634 | kik, rahoitu, viron, lopetat, kansall, nro | ei |

## Teema × maapari

Maaparit, joilla on hankkeita samassa teemassa: **134**, joista ilman yhtään vahvistettua yhteistyöpolkua **79**.

| Teema | Maat | Hankkeita | Yhteys |
|---|---|---|---|
| T1 | EE–FI | 40 + 68 | ei |
| T5 | DE-NI–EE | 48 + 47 | ei |
| T6 | DE-NI–EE | 19 + 61 | ei |
| T5 | EE–IE | 47 + 17 | ei |
| T6 | EE–SE | 61 + 9 | ei |
| T4 | EE–FI | 9 + 51 | ei |
| T1 | DE-NI–FI | 5 + 68 | ei |
| T5 | EE–SE | 47 + 6 | ei |
| T6 | EE–IE | 61 + 4 | ei |
| T1 | DE-NI–EE | 5 + 40 | ei |
| T4 | FI–SE | 51 + 3 | ei |
| T2 | EE–FI | 9 + 16 | ei |
| T2 | DE-NI–EE | 15 + 9 | ei |
| T1 | EE–IE | 40 + 3 | ei |
| T7 | DE-NI–FI | 8 + 15 | ei |
| T5 | IE–SE | 17 + 6 | ei |
| T2 | EE–IE | 9 + 10 | ei |
| T3 | EE–FI | 3 + 28 | ei |
| T5 | LV–SE | 13 + 6 | ei |
| T8 | DE-NI–FI | 3 + 26 | ei |
| T8 | FI–SE | 26 + 3 | ei |
| T7 | EE–FI | 5 + 15 | ei |
| T2 | EE–SE | 9 + 7 | ei |
| T1 | DE-NI–LV | 5 + 12 | ei |
| T8 | DE-SH–FI | 2 + 26 | ei |

## Saarekkeet

| # | Solmuja | Maat | Hankkeet ja keskukset |
|---|---|---|---|
| 1 | 547 | DE-NI EE EU FI IE LV SE | A-EU-10ff A-EU-1892 A-EU-18f8 A-EU-1958 A-EU-88ad A-EU-e163 A-EU-fcae A-FI-0222 A-FI-0ebc A-FI-0f15 A-FI-1123 A-FI-1243 A-FI-1aa1 A-FI-1da3 A-FI-1f5c A-FI-1fc3 A-FI-2ee2 A-FI-2f32 A-FI-2fd2 A-FI-3a41 A-FI-50e3 A-FI-5129 A-FI-5277 A-FI-5770 A-FI-57a1 A-FI-593f A-FI-5bc3 A-FI-5cd8 A-FI-5ced A-FI-5cf5 A-FI-6420 A-FI-64c3 A-FI-6568 A-FI-663f A-FI-66ca A-FI-68d7 A-FI-6963 A-FI-71e2 A-FI-72e3 A-FI-8120 A-FI-8915 A-FI-8afc A-FI-92c9 A-FI-9393 A-FI-962e A-FI-99f9 A-FI-9d06 A-FI-9dfc A-FI-b6a0 A-FI-b9fb A-FI-bc80 A-FI-bf69 A-FI-c3c5 A-FI-c61b A-FI-c64f A-FI-cc7b A-FI-cf51 A-FI-d1fe A-FI-d390 A-FI-d4c5 A-FI-e29b A-FI-e34c A-FI-ed8e A-FI-efee A-FI-f0c7 A-FI-f130 A-FI-f1c6 A-FI-f357 E-IE-e6ef E-LV-6430 E-LV-8eeb E-LV-9406 E-LV-b130 E-LV-c39d E-LV-d12c E-LV-e70c F-LV-480a F-LV-594d F-LV-7d15 F-LV-cadf F-LV-dfd5 F-LV-f837 FI-01 FI-06 FI-07 FI-08 FI-09 FI-10 G-EE-439f H-DE-NI-d3f2 H-EE-6538 H-EU-8318 H-EU-9c3b H-EU-a88e H-EU-ff96 H-FI H-FI-10e9 H-FI-AKA H-FI-f9ae H-IE-9561 H-IE-GAL H-IE-LIFE H-LV I-DE-NI-c078 I-EE-14ca I-EU-414b I-EU-598e I-EU-f185 I-EU-f393 I-FI-9408 I-FI-9f42 I-FI-b431 I-IE-b895 IE-01 J-SE-0e6e K-DE-NI-d14f K-EU-2e51 K-EU-48f5 K-FI-006d K-FI-0ac6 K-FI-1d92 K-FI-1fcb K-FI-519c K-FI-561d K-FI-6894 K-FI-6978 K-FI-6c73 K-FI-6f20 K-FI-7c34 K-FI-879d K-FI-9061 K-FI-9511 K-FI-a45d K-FI-ceda K-FI-e8b3 K-IE-7fa4 K-LV-4390 K-LV-74bd K-LV-cbb2 K-SE-dbb8 L-EE-89f5 L-EU-9184 L-EU-d0c3 L-FI-a176 L-FI-ba2f L-FI-dfbb L-FI-e958 L-FI-ea10 L-IE-4ec5 L-IE-b2a4 L-IE-d4a5 L-IE-ed33 L-LV-05ed L-LV-1f9f L-LV-2005 L-LV-2b35 L-LV-42ff L-LV-50b4 L-LV-5d8c L-LV-6382 L-LV-8d1e L-LV-ec74 L-SE-5a2c LV-01 LV-03 M-FI-0c06 M-FI-0ce4 M-FI-17f1 M-FI-1bc7 M-FI-1cf3 M-FI-30d7 M-FI-361d M-FI-5dac M-FI-658f M-FI-9dbb M-FI-c70e M-FI-c9a7 M-FI-d55d M-FI-dc42 M-FI-dcd1 M-FI-e41c M-FI-e9ae M-FI-e9e8 M-FI-ebaa M-FI-f232 M-FI-f3b2 N-DE-NI-7c4b R-FI-0502 R-FI-1dd0 R-FI-4496 R-FI-4e79 R-FI-5c35 R-FI-6df1 R-FI-70e5 R-FI-7dd3 R-FI-ba80 R-FI-d49f R-FI-e3a3 S-EE-03b1 S-EE-0ad1 S-EE-0fd0 S-EE-11c2 S-EE-1ce9 S-EE-1df8 S-EE-23e7 S-EE-2691 S-EE-2863 S-EE-2947 S-EE-2a58 S-EE-2e76 S-EE-2fd4 S-EE-3939 S-EE-45b4 S-EE-4947 S-EE-5077 S-EE-5520 S-EE-5fd4 S-EE-6042 S-EE-66aa S-EE-8197 S-EE-85a7 S-EE-8822 S-EE-8d34 S-EE-9103 S-EE-9400 S-EE-9a11 S-EE-9b9c S-EE-a6a5 S-EE-a921 S-EE-aca9 S-EE-af7b S-EE-b470 S-EE-c037 S-EE-c453 S-EE-c801 S-EE-d252 S-EE-d450 S-EE-e2ae S-EE-e7d8 S-EE-e9d9 S-EE-fdc0 S-EE-fe01 T-SE-bda3 V-EE-0b09 V-EE-1653 V-EE-1e63 V-EE-23f0 V-EE-2d14 V-EE-2d74 V-EE-41f4 V-EE-4eb4 V-EE-5816 V-EE-657c V-EE-68d6 V-EE-7b2b V-EE-7f94 V-EE-869e V-EE-8898 V-EE-95f8 V-EE-a38b V-EE-b287 V-EE-bb80 V-EE-bff8 V-EE-c03a V-EE-cf0a V-EE-d59e V-EE-db4f V-EE-df6e V-EE-ed09 V-EE-f333 V-EE-fd78 V-EE-fdb3 X-FI-PEATRESC X-IE-GAL X-IE-LIFE X-IE-NAT Y-FI-4130 Y-FI-4f01 Y-FI-5dfc Y-FI-7db4 Y-FI-8287 Y-FI-ba1b Y-FI-e434 |
| 2 | 21 | DE-NI SE | I-DE-NI-1d0c L-SE-1410 |
| 3 | 18 | EE | S-EE-1185 S-EE-1d12 S-EE-34b1 S-EE-415d S-EE-4244 S-EE-4504 S-EE-490d S-EE-8b8d S-EE-9966 S-EE-bb11 S-EE-d9a4 S-EE-e774 S-EE-eb9e S-EE-ee95 V-EE-5807 V-EE-efdf V-EE-f93f |
| 4 | 12 | DE-NI | K-DE-NI-36d2 K-DE-NI-9d56 K-DE-NI-a456 K-DE-NI-b8d9 K-DE-NI-e715 K-DE-NI-f68e NI-01 NI-02 NI-03 |
| 5 | 11 | SE | L-SE-350f |
| 6 | 9 | EE | EE-02 V-EE-0a98 V-EE-3a13 V-EE-4177 V-EE-8c2f V-EE-9bf8 V-EE-fac4 V-EE-ff23 |
| 7 | 8 | FI | FI-02 FI-03 K-FI-56cf K-FI-e290 |
| 8 | 7 | DE-NI | K-DE-NI-1c15 K-DE-NI-209b K-DE-NI-9595 K-DE-NI-af02 K-DE-NI-cf1c K-DE-NI-f620 |
| 9 | 6 | DE-SH | D-DE-SH-5a27 |
| 10 | 6 | EE | V-EE-3d47 V-EE-7917 V-EE-afa9 V-EE-c24e V-EE-d0de |
| 11 | 6 | EU | K-EU-0882 |
| 12 | 5 | IE | IE-02 |
| 13 | 5 | DE-NI | K-DE-NI-1746 K-DE-NI-dab1 N-DE-NI-3cfd |
| 14 | 5 | DE-NI | E-DE-NI-3e4b |
| 15 | 5 | DE-NI | D-DE-NI-c0f2 E-DE-NI-b06d |
| 16 | 5 | EE | S-EE-3117 S-EE-c457 V-EE-097f V-EE-ff69 |
| 17 | 5 | SE | L-SE-53b2 |
| 18 | 4 | DE-NI | K-DE-NI-03c5 K-DE-NI-6c80 N-DE-NI-f0b5 |
| 19 | 4 | DE-NI | K-DE-NI-3eb1 K-DE-NI-ee94 N-DE-NI-87e7 |
| 20 | 4 | DE-NI | N-DE-NI-4d66 N-DE-NI-8050 |
| 21 | 4 | DE-NI | K-DE-NI-1847 K-DE-NI-34e3 N-DE-NI-bfc3 |
| 22 | 4 | DE-NI | K-DE-NI-0e2b K-DE-NI-61e6 K-DE-NI-c1d3 |
| 23 | 4 | EU FI | A-EU-e4f8 H-FI-e0b1 |
| 24 | 4 | FI | K-FI-06b9 K-FI-b095 |
| 25 | 4 | FI | K-FI-050e K-FI-b38f M-FI-0039 |
| 26 | 4 | FI | K-FI-665a K-FI-9cd5 R-FI-827f |
| 27 | 4 | IE | K-IE-0b63 |
| 28 | 3 | LV | LV-02 |
| 29 | 3 | DE-NI | K-DE-NI-a450 K-DE-NI-accd |
| 30 | 3 | DE-NI | N-DE-NI-bdcf |
| 31 | 3 | DE DE-NI | K-DE-NI-44a1 N-DE-NI-a693 |
| 32 | 3 | DE DE-NI | K-DE-NI-0499 K-DE-NI-77b2 |
| 33 | 3 | DE-NI | K-DE-NI-bf71 K-DE-NI-d8d1 |
| 34 | 3 | DE-NI | L-DE-NI-aaba |
| 35 | 3 | EE | G-EE-abd0 G-EE-d519 |
| 36 | 3 | EE | V-EE-13e8 V-EE-181a |
| 37 | 3 | EE | V-EE-61dd V-EE-daf4 |
| 38 | 3 | EU | K-EU-5a7e |
| 39 | 3 | EU | K-EU-f426 |
| 40 | 3 | EU SE | H-EU-5c5b H-SE-aaec |
| 41 | 3 | EU | T-EU-73cb T-EU-88fc |
| 42 | 3 | FI | M-FI-82f3 M-FI-e7e8 |
| 43 | 3 | FI | R-FI-d7e0 R-FI-f457 |
| 44 | 3 | FI | K-FI-2fcc R-FI-fc0e |
| 45 | 3 | FI | K-FI-16d2 R-FI-b9d1 |
| 46 | 3 | FI | R-FI-34b2 R-FI-b490 |
| 47 | 3 | FI | M-FI-0705 R-FI-7ce4 |
| 48 | 3 | FI | I-FI-a184 |
| 49 | 3 | FI | K-FI-3bb2 R-FI-87f3 |
| 50 | 3 | FI | R-FI-727f |
| 51 | 3 | SE | K-SE-8b1e K-SE-be89 |
| 52 | 2 | DE-NI | N-DE-NI-3a4e |
| 53 | 2 | DE-NI | K-DE-NI-e147 |
| 54 | 2 | DE-NI | N-DE-NI-7c6e |
| 55 | 2 | DE-NI | N-DE-NI-a855 |
| 56 | 2 | DE-NI | K-DE-NI-bd6b |
| 57 | 2 | DE-NI | K-DE-NI-410f |
| 58 | 2 | DE-NI | K-DE-NI-9163 |
| 59 | 2 | DE-NI | K-DE-NI-ca87 |
| 60 | 2 | DE-NI | N-DE-NI-c83f |
| 61 | 2 | DE-NI | K-DE-NI-d3d6 |
| 62 | 2 | DE-NI | K-DE-NI-8755 |
| 63 | 2 | DE-NI | K-DE-NI-04a5 |
| 64 | 2 | DE-NI | K-DE-NI-c57b |
| 65 | 2 | DE-NI | K-DE-NI-3ac3 |
| 66 | 2 | DE-NI | K-DE-NI-6f11 |
| 67 | 2 | DE-NI | K-DE-NI-cad6 |
| 68 | 2 | DE-NI | L-DE-NI-83ea |
| 69 | 2 | DE-NI | N-DE-NI-f6eb |
| 70 | 2 | DE-NI | N-DE-NI-0c04 |
| 71 | 2 | DE-NI | K-DE-NI-f3b0 |
| 72 | 2 | EE | V-EE-282f |
| 73 | 2 | EE | V-EE-4e98 |
| 74 | 2 | EE | G-EE-32a3 |
| 75 | 2 | EE | V-EE-2de5 |
| 76 | 2 | EE | V-EE-e77d |
| 77 | 2 | EE | V-EE-4532 |
| 78 | 2 | EE | G-EE-4308 |
| 79 | 2 | EE | V-EE-7fa3 |
| 80 | 2 | EE | V-EE-5ba7 |
| 81 | 2 | EU | L-EU-9ecc |
| 82 | 2 | FI | R-FI-3f2a |
| 83 | 2 | FI | R-FI-d4ba |
| 84 | 2 | FI | R-FI-f466 |
| 85 | 2 | FI | M-FI-b2dd |
| 86 | 2 | FI | M-FI-3104 |
| 87 | 2 | FI | R-FI-aa38 |
| 88 | 2 | FI | R-FI-2806 |
| 89 | 2 | FI | R-FI-f1ce |
| 90 | 2 | FI | A-FI-de80 |
| 91 | 2 | FI | R-FI-a987 |
| 92 | 2 | FI | R-FI-e499 |
| 93 | 2 | FI | K-FI-8d28 |
| 94 | 2 | FI | K-FI-cb20 |
| 95 | 2 | FI | M-FI-f0a8 |
| 96 | 2 | FI | R-FI-437d |
| 97 | 2 | FI | K-FI-c4ea |
| 98 | 2 | FI | R-FI-b914 |
| 99 | 2 | FI | M-FI-9d56 |
| 100 | 2 | FI | M-FI-3e7b |
| 101 | 2 | FI | R-FI-295f |
| 102 | 2 | FI | R-FI-31ae |
| 103 | 2 | FI | R-FI-7f1e |
| 104 | 2 | FI | R-FI-17e2 |
| 105 | 2 | IE | K-IE-06fb |
| 106 | 2 | IE | K-IE-cee8 |
| 107 | 2 | IE | K-IE-0814 |
| 108 | 2 | IE | L-IE-f155 |
| 109 | 2 | IE | K-IE-d7ff |
| 110 | 2 | IE | K-IE-8525 |
| 111 | 2 | LV | K-LV-2fac |
| 112 | 2 | LV | K-LV-37ba |
| 113 | 2 | SE | J-SE-5a7e |
| 114 | 2 | SE | J-SE-b073 |
| 115 | 2 | SE | T-SE-5e29 |
| 116 | 2 | SE | J-SE-2f3b |
| 117 | 2 | SE | L-SE-0893 |
| 118 | 2 | SE | J-SE-50cf |
| 119 | 2 | SE | J-SE-a3d4 |
| 120 | 2 | IE | H-IE-JTF |
| 121 | 1 | DE-NI | K-DE-NI-7a94 |
| 122 | 1 | DE-NI | K-DE-NI-c05c |
| 123 | 1 | DE-NI | N-DE-NI-db2d |
| 124 | 1 | DE-NI | K-DE-NI-d90f |
| 125 | 1 | DE-NI | K-DE-NI-cc25 |
| 126 | 1 | DE-NI | K-DE-NI-e128 |
| 127 | 1 | EE | V-EE-8de1 |
| 128 | 1 | EE | G-EE-412f |
| 129 | 1 | EE | V-EE-0545 |
| 130 | 1 | EE | V-EE-5af6 |
| 131 | 1 | EE | G-EE-d33f |
| 132 | 1 | EE | V-EE-7bce |
| 133 | 1 | EE | V-EE-c306 |
| 134 | 1 | EE | S-EE-d518 |
| 135 | 1 | EE | G-EE-5263 |
| 136 | 1 | EU | A-EU-b538 |
| 137 | 1 | FI | R-FI-609b |
| 138 | 1 | FI | A-FI-4a0c |
| 139 | 1 | FI | A-FI-db3f |
| 140 | 1 | FI | A-FI-9293 |
| 141 | 1 | FI | A-FI-9f42 |
| 142 | 1 | FI | R-FI-1ba8 |
| 143 | 1 | FI | A-FI-4676 |
| 144 | 1 | FI | A-FI-7c97 |
| 145 | 1 | FI | A-FI-4690 |
| 146 | 1 | FI | A-FI-3609 |
| 147 | 1 | FI | A-FI-5eb8 |
| 148 | 1 | FI | A-FI-822d |
| 149 | 1 | FI | R-FI-dba7 |
| 150 | 1 | FI | R-FI-3f20 |
| 151 | 1 | FI | A-FI-7b9e |
| 152 | 1 | FI | A-FI-ace0 |
| 153 | 1 | FI | A-FI-4167 |
| 154 | 1 | FI | A-FI-9ed2 |
| 155 | 1 | FI | A-FI-e8bb |
| 156 | 1 | FI | A-FI-5a0a |
| 157 | 1 | FI | A-FI-5a0a5772 |
| 158 | 1 | FI | A-FI-d1f1 |
| 159 | 1 | FI | A-FI-cf8d |
| 160 | 1 | FI | A-FI-6f78 |
| 161 | 1 | FI | A-FI-fce4 |
| 162 | 1 | FI | A-FI-a2a9 |
| 163 | 1 | FI | A-FI-c8ed |
| 164 | 1 | FI | A-FI-f4e7 |
| 165 | 1 | FI | A-FI-cbd0 |
| 166 | 1 | FI | A-FI-57d7 |
| 167 | 1 | FI | A-FI-d43e |
| 168 | 1 | FI | A-FI-fb04 |
| 169 | 1 | FI | A-FI-c053 |
| 170 | 1 | FI | A-FI-56ce |
| 171 | 1 | IE | E-IE-9275 |
| 172 | 1 | IE | E-IE-2cb2 |
| 173 | 1 | IE | E-IE-9676 |
| 174 | 1 | DE-SH | X-DE-SH |
