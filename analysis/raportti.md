# Yhteysanalyysi

_Generoitu skriptillä `scripts/analyze.py`. Älä muokkaa käsin._

## Yhteenveto

- Toimijoita yhteistyöverkossa: **939**, vahvistettuja yhteistyösärmiä **910** (lisäksi 3 vahvistamatonta, jotka eivät ole mukana saarekkeissa eikä keskeisyydessä).
- Erillisiä yhteistyösaarekkeita: **159**, joista **34** sisältää vähintään kaksi hanketta tai keskusta (loput ovat yksittäisiä hankkeita toteuttajineen). Suurin kattaa 538 toimijaa.
- Usean maan saarekkeita: **6**. Maiden välisiä vahvistettuja yhteistyösärmiä: **72**.
- Yhteisjulkaisut mukaan lukien (organisaatioiden yhteiset turvemaa- ja maaperäjulkaisut, OpenAIRE): yhteisjulkaisusärmiä **97**, joista maiden välisiä **54**; saarekkeita **155**, joista usean maan **4**. Päällekkäisyysparien yhteys lasketaan tässä verkossa.
- Sisällöltään samankaltaisia hankepareja (tekstin samankaltaisuus ≥ 0.2, 508 vertailtavaa hanketta): **1678**. Niistä
  - rinnakkaisia ilman yhteyttä (sama maa, samaan aikaan, ei yhteistä toimijaa eikä polkua ≤ 3); kohdekohtaisissa toteutushankkeissa tämä on usein tarkoituksellista, menetelmä- ja suunnitteluhankkeissa se viittaa päällekkäiseen työhön: **244**
  - peräkkäisiä samassa maassa ilman yhteyttä: **447**
  - puuttuvia maiden välisiä yhteyksiä: **22**
  - yhteydessä olevia (yhteinen toimija tai lyhyt polku): **613**
  - saman hankekokonaisuuden osia: **7**
  - pareja, joissa toisen hankkeen toimija ei ole tiedossa (esim. henkilökohtainen apuraha), joten yhteyttä ei voi arvioida: **345**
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

- DE-NI–EU: 9 (lähteellä vahvistettu)
- DE-NI–IE: 2 (lähteellä vahvistettu)
- DE-NI–SE: 2 (lähteellä vahvistettu)
- DE–DE-NI: 3 (lähteellä vahvistettu)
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
| Luonnonvarakeskus (Luke) | FI | 58 | 2 | 0.1331 |
| Tartu Ülikool | EE | 41 | 0 | 0.077 |
| Teagasc | IE | 7 | 0 | 0.0568 |
| LSFRI Silava | LV | 15 | 1 | 0.0555 |
| Eesti Maaülikool | EE | 36 | 0 | 0.0407 |
| Ilmatieteen laitos | FI | 21 | 2 | 0.0379 |
| Metsähallitus | FI | 7 | 0 | 0.0334 |
| Latvian yliopisto | LV | 10 | 1 | 0.0312 |
| Itä-Suomen yliopisto | FI | 29 | 1 | 0.0304 |
| Latvia University of Life Sciences and Technologies | LV | 4 | 1 | 0.0284 |

## Osaamiskeskusten yhteiset organisaatiot

- H-FI ↔ H-FI-AKA: hy, il
- H-IE-GAL ↔ H-IE-LIFE: galway

## Päällekkäisyyden menetelmä

Hankkeiden nimi, kuvaus ja tuotokset verrataan TF-IDF-painotettuina. Monikielinen käsitesanasto yhdistää saman asian eri kielillä (esim. turve, peat, torv, kūdra, Torf). Samankaltaisuus on kosini väliltä 0–1. Kynnys on valittu tarkastelemalla pareja käsin, joten alla on tulokset usealla kynnyksellä. Eri kielillä kuvatut ja eri maiden hankkeet saavat järjestelmällisesti matalampia arvoja, koska paikannimet ja kielikohtaiset sanat eivät osu yhteen.

Lähdeaineiston kuvaukset ovat lyhyitä (keskimäärin noin 200 merkkiä), mikä heikentää erottelukykyä. Tulokset ovat ehdokkaita tarkistettavaksi, eivät todettuja päällekkäisyyksiä.

| Kynnys | Pareja | saman kokonaisuuden osat | rinnakkainen ilman yhteyttä | peräkkäiset samassa maassa | puuttuva yhteys | yhteydessä | toimija ei tiedossa |
|---|---|---|---|---|---|---|---|
| 0.15 | 2854 | 12 | 558 | 746 | 118 | 898 | 522 |
| 0.2 | 1678 | 7 | 244 | 447 | 22 | 613 | 345 |
| 0.25 | 1146 | 5 | 123 | 323 | 4 | 406 | 285 |
| 0.3 | 719 | 4 | 69 | 166 | 1 | 253 | 226 |
| 0.35 | 462 | 4 | 44 | 69 | 0 | 156 | 189 |
| 0.4 | 382 | 4 | 28 | 52 | 0 | 121 | 177 |

## Rinnakkainen ilman yhteyttä (15 samankaltaisinta)

_sama maa, samaan aikaan, ei yhteistä toimijaa eikä yhteistyöpolkua. Voi olla tarkoituksellista (eri kohteet) tai päällekkäistä työtä (sama menetelmä tai suunnittelu kahteen kertaan)._

| A | B | Samankaltaisuus | Yhteiset käsitteet ja sanat | Samaan aikaan |
|---|---|---|---|---|
| A-FI-1fc3 ECO-WADE - carbon and groundwater dynamics in Euro | A-FI-2fd2 MiDiPeat - peat microbial diversity and carbon dyn | 0.822 | euroopp, yhteish, akatemi, suomen, dynamic, europea | kyllä |
| M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | M-FI-f232 Suunnitteluhanke TURPO – turvekasvualustojen hiile | 0.644 | kaakkoi, msr, rahasto, elinvoi, suomen, suo | kyllä |
| M-FI-361d Ilmastokestävää metsänhoitoa Kainuuseen | M-FI-82f3 Kaliumilla turvemaat tuottamaan (KaTu) | 0.632 | msr, rahasto, pohjois, elinvoi, suomen, suo | ? |
| M-FI-361d Ilmastokestävää metsänhoitoa Kainuuseen | M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | 0.597 | msr, rahasto, elinvoi, suomen, ilmasto, suo | kyllä |
| M-FI-361d Ilmastokestävää metsänhoitoa Kainuuseen | M-FI-ebaa Turvemaiden viljanviljelyssä syntyvä ilmasto- ja v | 0.576 | msr, rahasto, pohjois, elinvoi, suomen, ilmasto | kyllä |
| M-FI-82f3 Kaliumilla turvemaat tuottamaan (KaTu) | M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | 0.556 | msr, rahasto, elinvoi, suomen, suo, turvema | ? |
| M-FI-0c06 Suometsien puunkorjuun uudet tuulet | M-FI-82f3 Kaliumilla turvemaat tuottamaan (KaTu) | 0.551 | msr, rahasto, pohjois, elinvoi, suomen, suo | ? |
| A-FI-c64f Sphagnum mosses as ecosystem engineers in transiti | A-FI-d1fe Suomen soiden karhukaiset bioindikaattorina soiden | 0.54 | koneen, saatio, vaitost, suo, rahoitt | kyllä |
| M-FI-82f3 Kaliumilla turvemaat tuottamaan (KaTu) | M-FI-ebaa Turvemaiden viljanviljelyssä syntyvä ilmasto- ja v | 0.536 | msr, rahasto, pohjois, elinvoi, suomen, suo | ? |
| R-FI-0502 Biomassojen viljely ja kuivike- ja kasvuturvetta k | R-FI-3f2a Biomassojen viljely ja kuivike- ja kasvuturvetta k | 0.505 | kasvutu, biomass, muuteta, hamk, biokasv, tuotant | kyllä |
| V-EE-5816 Süsinikubilanss kuuse-kase segametsade vanusereas | V-EE-df6e Soode ökoloogilise funktsionaalsuse tagamiseks vaj | 0.499 | kik, rahoitu, viron, lopetat, kansall, nro | kyllä |
| V-EE-0b09 Soode ökoloogilise funktsionaalsuse tagamiseks vaj | V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | 0.485 | kik, rahoitu, viron, lopetat, kansall, nro | kyllä |
| M-FI-0c06 Suometsien puunkorjuun uudet tuulet | M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | 0.484 | msr, rahasto, elinvoi, suomen, suo | kyllä |
| M-FI-0c06 Suometsien puunkorjuun uudet tuulet | M-FI-ebaa Turvemaiden viljanviljelyssä syntyvä ilmasto- ja v | 0.474 | msr, rahasto, pohjois, elinvoi, suomen, suo | kyllä |
| M-FI-5dac Suometsiin liittyvän tiedon lisääminen ja osaamise | M-FI-9d56 Turvemaiden Ilmastoviisas Käyttö | 0.469 | msr, rahasto, elinvoi, suomen, suo | ? |

## Puuttuva yhteys (15 samankaltaisinta)

_eri maat, ei yhteistyöpolkua._

| A | B | Samankaltaisuus | Yhteiset käsitteet ja sanat | Samaan aikaan |
|---|---|---|---|---|
| L-EU-9184 Multi-stakeholder Landscape and Technical Innovati | L-EU-9ecc Scaling Up PEatland Restoration in EUrope | 0.32 | eurosit, ghg, verenig, ochrony, beheer, annuall | kyllä |
| I-DE-NI-1d0c Blue Transition – How to make my region climate re | I-EU-598e Care-Peat – Carbon loss reduction from peatlands:  | 0.292 | france, univers, netherl, recherc, rennes, geologi | ? |
| L-LV-6382 Restoring EU priority grasslands and promoting the | L-SE-0893 Restoration of habitats rich in trees and shrubs | 0.256 | grassla, urgent, rich, habitat, fragmen, require | kyllä |
| K-EU-0882 BUFFER carbon + water in peatlands: landscape-base | K-EU-48f5 Carbon Connects | 0.254 | netherl, belgium, chambre, agricul, france, univers | kyllä |
| LV-03 Ilmastopolitiikkaan sovitetut ratkaisut nostetuill | NI-02 Produktketten aus Niedermoorbiomasse (paludikulttu | 0.249 | paludik, paludikulttuuri, turve | kyllä |
| I-EU-598e Care-Peat – Carbon loss reduction from peatlands:  | K-EU-48f5 Carbon Connects | 0.237 | united, kingdom, netherl, univers, trust, france | ? |
| L-FI-ea10 Restoring the hydrological integrity of wetland ha | L-SE-350f Restoration of EU Redlisted Annex I habitats, depe | 0.237 | most, origina, last, remains, habitat, serious | kyllä |
| L-IE-f155 Restoring Active Raised Bog in Ireland's SAC Netwo | L-LV-2005 Conservation and Management of Priority Wetland Ha | 0.237 | raised, bogs, active, now, nat, drainag | kyllä |
| L-EU-d0c3 Reduction of CO2 emissions by restoring degraded p | L-LV-8d1e Sustainable and responsible management and re-use  | 0.228 | stored, accordi, carbon, least, degrada, ccm | kyllä |
| K-DE-NI-9d56 Planning for the renaturation of the Steinmoor | K-FI-6c73 Konttisuo restoration plan | 0.227 | plan, norther, restora, suunnittelu, luonto, ennallistaminen | ei |
| L-EU-9ecc Scaling Up PEatland Restoration in EUrope | L-EU-d0c3 Reduction of CO2 emissions by restoring degraded p | 0.224 | saksan, koordin, km2, estimat, degrade, nabu | ei |
| A-EU-10ff REWET - REstoration of WETlands to minimise emissi | H-IE-9561 PALUdiculture large-Scale DEMOnstrationS | 0.222 | europe, social, models, range, provide, horizon | kyllä |
| I-EU-598e Care-Peat – Carbon loss reduction from peatlands:  | K-EU-0882 BUFFER carbon + water in peatlands: landscape-base | 0.22 | france, netherl, univers, west, north, ydinhan | ? |
| L-LV-2005 Conservation and Management of Priority Wetland Ha | L-SE-0893 Restoration of habitats rich in trees and shrubs | 0.219 | now, life13, negativ, highly, particu, nat | kyllä |
| L-FI-ea10 Restoring the hydrological integrity of wetland ha | L-SE-1410 Improving connectivity, hydrology, habitats and wa | 0.215 | ditches, souther, habitat, quality, intensi, species | ei |

## Peräkkäiset samassa maassa (15 samankaltaisinta)

_sama maa, eri aikaan, ei yhteistä toimijaa eikä polkua (toisto tai jatko ilman yhteyttä)._

| A | B | Samankaltaisuus | Yhteiset käsitteet ja sanat | Samaan aikaan |
|---|---|---|---|---|
| A-FI-1fc3 ECO-WADE - carbon and groundwater dynamics in Euro | A-FI-5ced PRENIC - peatland rewetting in nitrogen-contaminat | 0.728 | euroopp, yhteish, akatemi, suomen, suo, rahoitt | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-4eb4 Süsinikubilanss palumännikute vanusereas | 0.699 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-b287 Hall-lepikud Eesti metsade süsinikubilansis | 0.694 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-a38b Kuivendamise mõju viljakate soometsade süsinikubil | 0.679 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d14 Süsinikubilanss viljakate kuusikute vanusereas | V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | 0.672 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | V-EE-4eb4 Süsinikubilanss palumännikute vanusereas | 0.662 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-d59e Kasvukoha süsinikubilansi dünaamika lageraie järgs | 0.661 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4eb4 Süsinikubilanss palumännikute vanusereas | V-EE-f93f Reduction of CO2 emissions by restoring degraded p | 0.656 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | V-EE-a38b Kuivendamise mõju viljakate soometsade süsinikubil | 0.643 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-a38b Kuivendamise mõju viljakate soometsade süsinikubil | V-EE-f93f Reduction of CO2 emissions by restoring degraded p | 0.637 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d14 Süsinikubilanss viljakate kuusikute vanusereas | V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | 0.636 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-4e98 Eesti põllumajandusmuldade orgaanilise süsiniku si | V-EE-5816 Süsinikubilanss kuuse-kase segametsade vanusereas | 0.636 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d74 Metsakuivenduse elustikumõjude leevendusmeetmete v | V-EE-b287 Hall-lepikud Eesti metsade süsinikubilansis | 0.633 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-2d14 Süsinikubilanss viljakate kuusikute vanusereas | V-EE-f93f Reduction of CO2 emissions by restoring degraded p | 0.631 | kik, rahoitu, viron, lopetat, kansall, nro | ei |
| V-EE-b287 Hall-lepikud Eesti metsade süsinikubilansis | V-EE-f93f Reduction of CO2 emissions by restoring degraded p | 0.627 | kik, rahoitu, viron, lopetat, kansall, nro | ei |

## Teema × maapari

Maaparit, joilla on hankkeita samassa teemassa: **134**, joista ilman yhtään vahvistettua yhteistyöpolkua **79**.

| Teema | Maat | Hankkeita | Yhteys |
|---|---|---|---|
| T1 | EE–FI | 39 + 68 | ei |
| T5 | DE-NI–EE | 37 + 42 | ei |
| T6 | DE-NI–EE | 16 + 60 | ei |
| T5 | EE–IE | 42 + 17 | ei |
| T6 | EE–SE | 60 + 9 | ei |
| T4 | EE–FI | 9 + 51 | ei |
| T1 | DE-NI–FI | 5 + 68 | ei |
| T5 | EE–SE | 42 + 6 | ei |
| T6 | EE–IE | 60 + 4 | ei |
| T1 | DE-NI–EE | 5 + 39 | ei |
| T4 | FI–SE | 51 + 3 | ei |
| T2 | EE–FI | 8 + 16 | ei |
| T7 | DE-NI–FI | 8 + 15 | ei |
| T1 | EE–IE | 39 + 3 | ei |
| T5 | IE–SE | 17 + 6 | ei |
| T2 | DE-NI–EE | 11 + 8 | ei |
| T3 | EE–FI | 3 + 28 | ei |
| T2 | EE–IE | 8 + 10 | ei |
| T5 | LV–SE | 13 + 6 | ei |
| T8 | DE-NI–FI | 3 + 26 | ei |
| T8 | FI–SE | 26 + 3 | ei |
| T7 | EE–FI | 5 + 15 | ei |
| T1 | DE-NI–LV | 5 + 12 | ei |
| T2 | EE–SE | 8 + 7 | ei |
| T8 | DE-SH–FI | 2 + 26 | ei |

## Saarekkeet

| # | Solmuja | Maat | Hankkeet ja keskukset |
|---|---|---|---|
| 1 | 538 | DE-NI EE EU FI IE LV SE | A-EU-10ff A-EU-1892 A-EU-18f8 A-EU-1958 A-EU-88ad A-EU-e163 A-EU-fcae A-FI-0222 A-FI-0ebc A-FI-0f15 A-FI-1123 A-FI-1243 A-FI-1aa1 A-FI-1da3 A-FI-1f5c A-FI-1fc3 A-FI-2ee2 A-FI-2f32 A-FI-2fd2 A-FI-3a41 A-FI-50e3 A-FI-5129 A-FI-5277 A-FI-5770 A-FI-57a1 A-FI-593f A-FI-5bc3 A-FI-5cd8 A-FI-5ced A-FI-5cf5 A-FI-6420 A-FI-64c3 A-FI-6568 A-FI-663f A-FI-66ca A-FI-68d7 A-FI-6963 A-FI-71e2 A-FI-72e3 A-FI-8120 A-FI-8915 A-FI-8afc A-FI-92c9 A-FI-9393 A-FI-962e A-FI-99f9 A-FI-9d06 A-FI-9dfc A-FI-b6a0 A-FI-b9fb A-FI-bc80 A-FI-bf69 A-FI-c3c5 A-FI-c61b A-FI-c64f A-FI-cc7b A-FI-cf51 A-FI-d1fe A-FI-d390 A-FI-d4c5 A-FI-e29b A-FI-e34c A-FI-ed8e A-FI-efee A-FI-f0c7 A-FI-f130 A-FI-f1c6 A-FI-f357 E-IE-e6ef E-LV-6430 E-LV-8eeb E-LV-9406 E-LV-b130 E-LV-c39d E-LV-d12c E-LV-e70c F-LV-480a F-LV-594d F-LV-7d15 F-LV-cadf F-LV-dfd5 F-LV-f837 FI-01 FI-06 FI-07 FI-08 FI-09 FI-10 H-DE-NI-d3f2 H-EE-6538 H-EU-8318 H-EU-9c3b H-EU-a88e H-EU-ff96 H-FI H-FI-10e9 H-FI-AKA H-FI-f9ae H-IE-9561 H-IE-GAL H-IE-LIFE H-LV I-DE-NI-c078 I-EE-14ca I-EU-414b I-EU-598e I-EU-f185 I-EU-f393 I-FI-9408 I-FI-9f42 I-FI-b431 I-IE-b895 IE-01 J-SE-0e6e K-DE-NI-d14f K-EU-2e51 K-EU-48f5 K-FI-006d K-FI-0ac6 K-FI-1d92 K-FI-1fcb K-FI-519c K-FI-561d K-FI-6894 K-FI-6978 K-FI-6c73 K-FI-6f20 K-FI-7c34 K-FI-879d K-FI-9061 K-FI-9511 K-FI-a45d K-FI-ceda K-FI-e8b3 K-IE-7fa4 K-LV-4390 K-LV-74bd K-LV-cbb2 K-SE-dbb8 L-EE-89f5 L-EU-9184 L-EU-d0c3 L-FI-a176 L-FI-ba2f L-FI-dfbb L-FI-e958 L-FI-ea10 L-IE-4ec5 L-IE-b2a4 L-IE-d4a5 L-IE-ed33 L-LV-05ed L-LV-1f9f L-LV-2005 L-LV-2b35 L-LV-42ff L-LV-50b4 L-LV-5d8c L-LV-6382 L-LV-8d1e L-LV-ec74 L-SE-5a2c LV-01 LV-03 M-FI-0c06 M-FI-0ce4 M-FI-17f1 M-FI-1bc7 M-FI-1cf3 M-FI-30d7 M-FI-361d M-FI-5dac M-FI-658f M-FI-9dbb M-FI-c70e M-FI-c9a7 M-FI-d55d M-FI-dc42 M-FI-dcd1 M-FI-e41c M-FI-e9ae M-FI-e9e8 M-FI-ebaa M-FI-f232 M-FI-f3b2 R-FI-0502 R-FI-1dd0 R-FI-4496 R-FI-4e79 R-FI-5c35 R-FI-6df1 R-FI-70e5 R-FI-7dd3 R-FI-ba80 R-FI-d49f R-FI-e3a3 S-EE-03b1 S-EE-0ad1 S-EE-0fd0 S-EE-11c2 S-EE-1ce9 S-EE-1df8 S-EE-23e7 S-EE-2691 S-EE-2863 S-EE-2947 S-EE-2a58 S-EE-2e76 S-EE-2fd4 S-EE-3939 S-EE-45b4 S-EE-4947 S-EE-5077 S-EE-5520 S-EE-5fd4 S-EE-6042 S-EE-66aa S-EE-8197 S-EE-85a7 S-EE-8822 S-EE-8d34 S-EE-9103 S-EE-9400 S-EE-9a11 S-EE-9b9c S-EE-a6a5 S-EE-a921 S-EE-aca9 S-EE-af7b S-EE-b470 S-EE-c037 S-EE-c453 S-EE-c801 S-EE-d252 S-EE-d450 S-EE-e2ae S-EE-e7d8 S-EE-e9d9 S-EE-fdc0 S-EE-fe01 T-SE-bda3 V-EE-0b09 V-EE-1653 V-EE-1e63 V-EE-23f0 V-EE-2d14 V-EE-2d74 V-EE-41f4 V-EE-4eb4 V-EE-5816 V-EE-657c V-EE-68d6 V-EE-7b2b V-EE-7f94 V-EE-869e V-EE-8898 V-EE-95f8 V-EE-a38b V-EE-b287 V-EE-bb80 V-EE-bff8 V-EE-c03a V-EE-cf0a V-EE-d59e V-EE-db4f V-EE-df6e V-EE-ed09 V-EE-f333 V-EE-fd78 V-EE-fdb3 X-FI-PEATRESC X-IE-GAL X-IE-LIFE X-IE-NAT Y-FI-4130 Y-FI-4f01 Y-FI-5dfc Y-FI-7db4 Y-FI-8287 Y-FI-ba1b Y-FI-e434 |
| 2 | 21 | DE-NI SE | I-DE-NI-1d0c L-SE-1410 |
| 3 | 18 | EE | S-EE-1185 S-EE-1d12 S-EE-34b1 S-EE-415d S-EE-4244 S-EE-4504 S-EE-490d S-EE-8b8d S-EE-9966 S-EE-bb11 S-EE-d9a4 S-EE-e774 S-EE-eb9e S-EE-ee95 V-EE-5807 V-EE-efdf V-EE-f93f |
| 4 | 12 | DE-NI | K-DE-NI-36d2 K-DE-NI-9d56 K-DE-NI-a456 K-DE-NI-b8d9 K-DE-NI-e715 K-DE-NI-f68e NI-01 NI-02 NI-03 |
| 5 | 11 | SE | L-SE-350f |
| 6 | 9 | EE | EE-02 V-EE-0a98 V-EE-3a13 V-EE-4177 V-EE-8c2f V-EE-9bf8 V-EE-fac4 V-EE-ff23 |
| 7 | 8 | FI | FI-02 FI-03 K-FI-56cf K-FI-e290 |
| 8 | 7 | DE-NI | K-DE-NI-1c15 K-DE-NI-209b K-DE-NI-9595 K-DE-NI-af02 K-DE-NI-cf1c K-DE-NI-f620 |
| 9 | 6 | DE-SH | D-DE-SH-5a27 |
| 10 | 6 | EE | V-EE-3d47 V-EE-7917 V-EE-afa9 V-EE-c24e V-EE-d0de |
| 11 | 5 | IE | IE-02 |
| 12 | 5 | DE-NI | E-DE-NI-3e4b |
| 13 | 5 | DE-NI | D-DE-NI-c0f2 E-DE-NI-b06d |
| 14 | 5 | EE | S-EE-3117 S-EE-c457 V-EE-097f V-EE-ff69 |
| 15 | 5 | EU | K-EU-0882 |
| 16 | 5 | SE | L-SE-53b2 |
| 17 | 4 | DE-NI | K-DE-NI-0e2b K-DE-NI-61e6 K-DE-NI-c1d3 |
| 18 | 4 | EU FI | A-EU-e4f8 H-FI-e0b1 |
| 19 | 4 | FI | K-FI-06b9 K-FI-b095 |
| 20 | 4 | FI | K-FI-050e K-FI-b38f M-FI-0039 |
| 21 | 4 | FI | K-FI-665a K-FI-9cd5 R-FI-827f |
| 22 | 4 | IE | K-IE-0b63 |
| 23 | 3 | LV | LV-02 |
| 24 | 3 | DE-NI | K-DE-NI-1746 K-DE-NI-dab1 |
| 25 | 3 | DE-NI | K-DE-NI-a450 K-DE-NI-accd |
| 26 | 3 | DE DE-NI | K-DE-NI-0499 K-DE-NI-77b2 |
| 27 | 3 | DE-NI | K-DE-NI-1847 K-DE-NI-34e3 |
| 28 | 3 | DE-NI | K-DE-NI-3eb1 K-DE-NI-ee94 |
| 29 | 3 | DE-NI | K-DE-NI-bf71 K-DE-NI-d8d1 |
| 30 | 3 | DE-NI | K-DE-NI-03c5 K-DE-NI-6c80 |
| 31 | 3 | DE-NI | L-DE-NI-aaba |
| 32 | 3 | EE | V-EE-13e8 V-EE-181a |
| 33 | 3 | EE | V-EE-61dd V-EE-daf4 |
| 34 | 3 | EU | K-EU-5a7e |
| 35 | 3 | EU | K-EU-f426 |
| 36 | 3 | EU SE | H-EU-5c5b H-SE-aaec |
| 37 | 3 | EU | T-EU-73cb T-EU-88fc |
| 38 | 3 | FI | M-FI-82f3 M-FI-e7e8 |
| 39 | 3 | FI | R-FI-d7e0 R-FI-f457 |
| 40 | 3 | FI | K-FI-2fcc R-FI-fc0e |
| 41 | 3 | FI | K-FI-16d2 R-FI-b9d1 |
| 42 | 3 | FI | R-FI-34b2 R-FI-b490 |
| 43 | 3 | FI | M-FI-0705 R-FI-7ce4 |
| 44 | 3 | FI | I-FI-a184 |
| 45 | 3 | FI | K-FI-3bb2 R-FI-87f3 |
| 46 | 3 | FI | R-FI-727f |
| 47 | 3 | SE | K-SE-8b1e K-SE-be89 |
| 48 | 2 | DE-NI | K-DE-NI-e147 |
| 49 | 2 | DE DE-NI | K-DE-NI-44a1 |
| 50 | 2 | DE-NI | K-DE-NI-bd6b |
| 51 | 2 | DE-NI | K-DE-NI-410f |
| 52 | 2 | DE-NI | K-DE-NI-9163 |
| 53 | 2 | DE-NI | K-DE-NI-ca87 |
| 54 | 2 | DE-NI | K-DE-NI-d3d6 |
| 55 | 2 | DE-NI | K-DE-NI-8755 |
| 56 | 2 | DE-NI | K-DE-NI-04a5 |
| 57 | 2 | DE-NI | K-DE-NI-c57b |
| 58 | 2 | DE-NI | K-DE-NI-3ac3 |
| 59 | 2 | DE-NI | K-DE-NI-6f11 |
| 60 | 2 | DE-NI | K-DE-NI-cad6 |
| 61 | 2 | DE-NI | L-DE-NI-83ea |
| 62 | 2 | DE-NI | K-DE-NI-f3b0 |
| 63 | 2 | EE | V-EE-282f |
| 64 | 2 | EE | V-EE-4e98 |
| 65 | 2 | EE | V-EE-2de5 |
| 66 | 2 | EE | V-EE-e77d |
| 67 | 2 | EE | V-EE-4532 |
| 68 | 2 | EE | V-EE-7fa3 |
| 69 | 2 | EE | V-EE-5ba7 |
| 70 | 2 | EU | L-EU-9ecc |
| 71 | 2 | FI | R-FI-3f2a |
| 72 | 2 | FI | R-FI-d4ba |
| 73 | 2 | FI | R-FI-f466 |
| 74 | 2 | FI | M-FI-b2dd |
| 75 | 2 | FI | M-FI-3104 |
| 76 | 2 | FI | R-FI-aa38 |
| 77 | 2 | FI | R-FI-2806 |
| 78 | 2 | FI | R-FI-f1ce |
| 79 | 2 | FI | A-FI-de80 |
| 80 | 2 | FI | R-FI-a987 |
| 81 | 2 | FI | R-FI-e499 |
| 82 | 2 | FI | K-FI-8d28 |
| 83 | 2 | FI | K-FI-cb20 |
| 84 | 2 | FI | M-FI-f0a8 |
| 85 | 2 | FI | R-FI-437d |
| 86 | 2 | FI | K-FI-c4ea |
| 87 | 2 | FI | R-FI-b914 |
| 88 | 2 | FI | M-FI-9d56 |
| 89 | 2 | FI | M-FI-3e7b |
| 90 | 2 | FI | R-FI-295f |
| 91 | 2 | FI | R-FI-31ae |
| 92 | 2 | FI | R-FI-7f1e |
| 93 | 2 | FI | R-FI-17e2 |
| 94 | 2 | IE | K-IE-06fb |
| 95 | 2 | IE | K-IE-cee8 |
| 96 | 2 | IE | K-IE-0814 |
| 97 | 2 | IE | L-IE-f155 |
| 98 | 2 | IE | K-IE-d7ff |
| 99 | 2 | IE | K-IE-8525 |
| 100 | 2 | LV | K-LV-2fac |
| 101 | 2 | LV | K-LV-37ba |
| 102 | 2 | SE | J-SE-5a7e |
| 103 | 2 | SE | J-SE-b073 |
| 104 | 2 | SE | T-SE-5e29 |
| 105 | 2 | SE | J-SE-2f3b |
| 106 | 2 | SE | L-SE-0893 |
| 107 | 2 | SE | J-SE-50cf |
| 108 | 2 | SE | J-SE-a3d4 |
| 109 | 2 | IE | H-IE-JTF |
| 110 | 1 | DE-NI | K-DE-NI-7a94 |
| 111 | 1 | DE-NI | K-DE-NI-c05c |
| 112 | 1 | DE-NI | K-DE-NI-d90f |
| 113 | 1 | DE-NI | K-DE-NI-cc25 |
| 114 | 1 | DE-NI | K-DE-NI-e128 |
| 115 | 1 | EE | V-EE-8de1 |
| 116 | 1 | EE | V-EE-0545 |
| 117 | 1 | EE | V-EE-5af6 |
| 118 | 1 | EE | V-EE-7bce |
| 119 | 1 | EE | V-EE-c306 |
| 120 | 1 | EE | S-EE-d518 |
| 121 | 1 | EU | A-EU-b538 |
| 122 | 1 | FI | R-FI-609b |
| 123 | 1 | FI | A-FI-4a0c |
| 124 | 1 | FI | A-FI-db3f |
| 125 | 1 | FI | A-FI-9293 |
| 126 | 1 | FI | A-FI-9f42 |
| 127 | 1 | FI | R-FI-1ba8 |
| 128 | 1 | FI | A-FI-4676 |
| 129 | 1 | FI | A-FI-7c97 |
| 130 | 1 | FI | A-FI-4690 |
| 131 | 1 | FI | A-FI-3609 |
| 132 | 1 | FI | A-FI-5eb8 |
| 133 | 1 | FI | A-FI-822d |
| 134 | 1 | FI | R-FI-dba7 |
| 135 | 1 | FI | R-FI-3f20 |
| 136 | 1 | FI | A-FI-7b9e |
| 137 | 1 | FI | A-FI-ace0 |
| 138 | 1 | FI | A-FI-4167 |
| 139 | 1 | FI | A-FI-9ed2 |
| 140 | 1 | FI | A-FI-e8bb |
| 141 | 1 | FI | A-FI-5a0a |
| 142 | 1 | FI | A-FI-5a0a5772 |
| 143 | 1 | FI | A-FI-d1f1 |
| 144 | 1 | FI | A-FI-cf8d |
| 145 | 1 | FI | A-FI-6f78 |
| 146 | 1 | FI | A-FI-fce4 |
| 147 | 1 | FI | A-FI-a2a9 |
| 148 | 1 | FI | A-FI-c8ed |
| 149 | 1 | FI | A-FI-f4e7 |
| 150 | 1 | FI | A-FI-cbd0 |
| 151 | 1 | FI | A-FI-57d7 |
| 152 | 1 | FI | A-FI-d43e |
| 153 | 1 | FI | A-FI-fb04 |
| 154 | 1 | FI | A-FI-c053 |
| 155 | 1 | FI | A-FI-56ce |
| 156 | 1 | IE | E-IE-9275 |
| 157 | 1 | IE | E-IE-2cb2 |
| 158 | 1 | IE | E-IE-9676 |
| 159 | 1 | DE-SH | X-DE-SH |
