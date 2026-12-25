"""Hakulähteiden CSV-tulosten tuonti aineistoon.

Lukee hakulahteet/tulokset/*.csv (muoto: hakulahteet/tuontipohja.csv) ja muuntaa rivit
hankkeiksi, organisaatioiksi ja osallistumisiksi. Kaikki päätökset (pois rajaus, yhdistäminen
olemassa olevaan hankkeeseen, organisaatioiden tunnistus) ovat tässä tiedostossa näkyvinä
listoina, jotta ne voi tarkistaa ja korjata.

Teemat luokitellaan avainsanasäännöillä (THEME_RULES). Automaattisesti luokitellut hankkeet
merkitään kentällä auto_themes=True, ja ne kannattaa tarkistaa käsin.
"""
import csv, hashlib, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "hakulahteet" / "tulokset"

COUNTRY_MAP = {"Finland": "FI", "Sweden": "SE", "Estonia": "EE", "Latvia": "LV", "Ireland": "IE", "Germany": "DE-NI",
               "Suomi": "FI", "Ruotsi": "SE", "Viro": "EE", "Irlanti": "IE"}

# Rivit, jotka jäävät rajauksen ulkopuolelle (hankkeen nimi → peruste).
# Rajausta laajennettiin 2.11.2026: maaperän päästöt, hiilensidonta ja MRV ovat mukana myös kivennäismailla.
EXCLUDE = {
    "BioKas — Recycling-based growing media solutions": "yleinen ravinteiden kierrätys, ei turvemaa- tai turpeenkorvaajapainotusta",
    "Use of bio-ash-based materials as fertilisers on forest soils": "tuhkalannoitus metsämaille yleisesti, ei turvemaapainotusta",
    "Investment project/Utilisation of biomass-based materials as fertilisers on forest land": "tuhkalannoitus metsämaille yleisesti, ei turvemaapainotusta",
    # EU CAP Network (lähde 2)
    "Utilization of by-product of grain drying as material and energy": "viljankuivauksen sivuvirta, ei turvemaata",
}

# Saksan hankkeet muista osavaltioista kuin Niedersachsen jäävät aluerajauksen ulkopuolelle
EXCLUDE_COUNTRY = {"DE": "Saksa, muu osavaltio kuin Niedersachsen (aluerajauksen ulkopuolella)",
                   "DE-SH": "Saksa, Schleswig-Holstein (aluerajauksen ulkopuolella)"}

# Lähteen numero → tunnisteen etuliite (K = Kohesio, E = EU CAP Network / EIP)
SOURCE_PREFIX = {"1": "K", "2": "E", "3": "L", "4": "I", "5": "R", "6": "M", "7": "A", "8": "T", "9": "J", "11": "V", "14": "F", "20": "D", "22": "O", "23": "H", "27": "Y", "33": "S", "12": "G", "19": "N", "21": "B", "10": "W", "18": "P", "26": "C"}  # L = LIFE, I = keep.eu (Interreg), M = maaseutu.fi, A = research.fi, V = KIK (Viro), F = ESfondi (Latvia), D = DVS (Saksa), S = ETIS (Viro), G = RTK (Viro), N = Projektatlas Niedersachsen, B = Förderkatalog (Bund), W = SweCRIS, P = EPA Research (IE), C = Hiilestä kiinni (MMM)  # R = EURA 2021, O = OpenAIRE, H = CORDIS (Horizon), T = Tillväxtverket, J = Jordbruksverket/Landsbygdsnätverket (EIP)

# Rivit, jotka ovat jo aineistossa olevia hankkeita (nimi → olemassa oleva tunniste).
# Rivin tiedot täydentävät olemassa olevaa hanketta eivätkä luo uutta.
MATCH_EXISTING = {
    "Accelerating the JTF Restoration of Ostrobothnian Provinces": "FI-02",
    "Product chains of low bog biomass": "NI-02",
    "Aid for the revitalisation of historical peat extraction sites": "LV-02",
    "Restoration of drained, exhausted and abandoned peatlands": "EE-02",
    "Farm Carbon EIP": "IE-01",
    "FarmPEAT (Farm Payments for Ecological and Agricultural Transitions) Project": "IE-02",
    "Myrrestaurering i Norrbottens län": "K-SE-dbb8",
    # Avain "lähde:nimi" täsmää vain kyseisen lähteen rivin (sama nimi on Kohesiossa itse hankkeena)
    # EURA 2021 (lähde 5): Kohesiossa samat hankkeet englanninkielisillä nimillä
    "5:Hiilimarkkinoilta lisäarvoa turvetuotannosta poistettujen alueiden jatkokäyttöön (ArvoHiili)": "K-FI-0ac6",
    "5:Aurinkovoimalat suonpohjilla: vaikutukset pienilmastoon ja maaperäpäästöihin (AurinkoSuo)": "K-FI-9511",
    "5:Aurinkovoimalat suonpohjilla: vaikutukset pienilmastoon ja maaperäpäästöihin (AurinkoSuo) - investointihanke": "K-FI-9511",  # hankepari käsitellään yhtenä
    "5:BioKas - Biohiilestä kasvua – kohti turpeetonta yhteiskuntaa": "K-FI-050e",
    "8:MEQAL-Methane Quantization and Localization": "K-FI-1d92",
    "8:PRESERVE: Protection and REStoration of peatland biodiversity, and Ecosystem seRVicEs in Natura 2000 sites": "K-EU-2e51",
    # 24.11.2026: keep.eu (4), research.fi (7) ja EURA (5) samoja hankkeita kuin Kohesiossa tai käsin kirjatuissa
    "4:PRESERVE – Protection and restoration of peatland biodiversity and ecosystem services in Natura 2000": "K-EU-2e51",
    "4:BUFFER+ – carbon and water in peatlands: landscape-based solutions for climate adaptation": "K-EU-0882",
    "4:Carbon Connects (CConnects)": "K-EU-48f5",
    "4:Smart Carbon Farming": "K-DE-NI-d14f",
    "5:Konttisuon kosteikkosuunnitelma": "K-FI-6c73",  # 21.12.2026: sama JTF-hanke Kohesiossa englanniksi
    # 10.12.2026: Projektatlas Niedersachsen (19) – samat EFRE-hankkeet kuin Kohesiossa (englanninkieliset nimet) ja keep.eussa
    "19:Moorbeweidung Dümmerniederung, Steinfelder und Südlohner Moor": "K-DE-NI-9163",
    "19:Renaturierung landeseigener Moore": "K-DE-NI-8755",
    "19:Klimatools - Klimaschutz und Biodiversität der Diepholzer Moorniederung": "K-DE-NI-accd",
    "19:Moorland® - KlimaSpende Niedersachsen": "K-DE-NI-a450",
    "19:Sukzession der Libellenfauna einer Torfmooskultur": "K-DE-NI-cad6",
    "19:WetWeb Organic Soils - Vernetzte Forschung für Moor und Klima": "K-DE-NI-f3b0",
    "19:Klimaschutzorientierte Landwirtschaft im Gnarrenburger Moor": "K-DE-NI-7a94",
    "19:Modellprojekt Gnarrenburger Moor - Unterflurbewässerung im Praxisversuch": "K-DE-NI-cc25",
    "19:Gnarrenburger Moor – Gebietskonzept und Wassermanagement": "K-DE-NI-c05c",
    "19:Monitoring des Torfmoosfeldes im Ahlenmoor": "K-DE-NI-34e3",
    "19:Moor-Informationssystem für den Landkreis Emsland (EL-MIS)": "K-DE-NI-ee94",
    "19:Moorgebiet Moorhausen, Versuch- und Demonstrationsflächen": "K-DE-NI-03c5",
    "19:Optimierung der Vernässung des Naturschutzgebietes „Bockholter Dose“": "K-DE-NI-3eb1",
    "19:Optimierung des Wassermanagements im Moorgebiet von Moorhausen (Varel)": "K-DE-NI-6c80",
    "19:Moorvernässung Ahrensfelder Moor": "K-DE-NI-bf71",
    "19:Regeneration einer Hochmoorfläche im Günnemoor": "K-DE-NI-d8d1",
    "19:Vorstudie zum Klimaschutzprojekt Steinfelder Moor": "K-DE-NI-d3d6",
    "19:Erarbeitung von Prioritäten im Moor- und Klimaschutz im Landkreis Stade": "K-DE-NI-dab1",
    "19:Klimaschutz durch das Dahlenburger Moor": "K-DE-NI-e147",
    "19:Wiedervernässung Sauerbach": "K-DE-NI-0e2b",
    "19:Pilotstudie zu Torfmoosen im Großen Moor bei Gifhorn": "K-DE-NI-c1d3",
    "19:Management von Hochmoorflächen": "K-DE-NI-9595",
    "19:Flächenvernässung bei Westerbeck": "K-DE-NI-61e6",
    "19:Monitoring von Moorwasserständen": "K-DE-NI-1c15",
    "19:Optimierung des Wasserhaushalts in Hochmooren der Dieph. Moorniederung": "K-DE-NI-a456",
    "19:Einrichtung einer „Kompetenzstelle Paludikultur“": "K-DE-NI-f68e",
    "19:Wiedervernässung des Hangmoores am Forstort Wildenkiel": "K-DE-NI-3ac3",
    "19:Wiedervernässung des Hangmoores Friedrichshäuser Bruch": "K-DE-NI-6f11",
    "19:Produktketten aus Niedermoorbiomasse": "NI-02",
    "19:Wiedervernässung des Hangmoores am Forstort Wurmberg/Böser Hund": "K-DE-NI-c57b",
    "19:Umsetzung und Erprobung hydrologischer Optimierungsmaßnahmen in Hochmoor": "K-DE-NI-e715",
    "19:Mäh4Moor - Nachhaltige Moorentwicklung durch Schafhaltung": "K-DE-NI-ca87",
    "19:Optimierung des Wasserhaushaltes in ausgewählten Mooren der Südheide": "K-DE-NI-b8d9",
    "19:Wiedervernässung „Totes Moor“": "K-DE-NI-e128",
    "19:Netzwerk Moorpflege und Moorbewirtschaftung Elbe-Weser (Netzwerk Moor)": "K-DE-NI-1847",
    "19:Paludi & Markt": "I-EU-f393",
    "19:Peat free substraines": "I-DE-NI-c078",
    "19:Paludi Bouw": "I-EU-f185",
    "19:BUFFER+ – BUFFER carbon + water in peatlands: landscapebased solutions for climate adaptation": "K-EU-0882",
    "4:CANN – Collaborative Action for the Natural Network": "K-IE-0b63",
    "4:Co-operation Across Borders for Biodiversity": "K-IE-06fb",
    "4:Improving cross border cooperation in the field of peat fire prevention and response": "K-LV-37ba",
    "7:TurVI - työkaluja turvemaiden metsien käytön vesistö- ja ilmastovaikutusten torjuntaan": "K-FI-ceda",
    "7:Hiiliviisas suometsän hoito": "K-FI-879d",
    "7:Sulfa II - happamuuden ennakointi turvetuotantoalueilla": "K-FI-e8b3",
    "4:CANAPE – Creating A New Approach to Peatland Ecosystems": "K-EU-f426",
    "4:PeatEU – Ambitious policies for peatland restoration, conservation and sustainable management in Europe": "K-EU-5a7e",
    "3:LIFE IP Peatlands and People - Irelands Climate Action Catalyst": "X-IE-LIFE",  # vertailukohde, sama LIFE IP
    # 24.11.2026: aiemmat haut (EURA 3.11., KIK 3.11., ESfondi 4.11.) – samat hankkeet kuin Kohesiossa, LIFE-tietokannassa tai käsin kirjatuissa
    "5:Vastuullista metsäsuunnittelua kuntametsänomistajille": "K-FI-1fcb",
    "5:Satakunnan muuttuvat suomaat: turvetuotannosta uusiin elinkeinoihin ja merkityksiin": "K-FI-7c34",
    "5:NEVALA – Turvetuotantoalueiden ennallistamisen selvitystä ja neuvontaa Keski-Suomen, Satakunnan ja Pirkanmaan alueilla": "K-FI-56cf",
    "5:TURBITS, Turvemaiden uudet viljelykasvit sekä biosivuvirrat: Tuotantoketjut, arvoaineet ja kiertotalous": "K-FI-6f20",
    "5:PohjaNeva - Vauhtia pohjalaismaakuntien JTF-ennallistamisiin": "FI-02",
    "5:Kasvua sammalesta Pohjois-Karjala (SAMPO)": "FI-10",
    "5:Suo 2.0 - Kokonaiskestävyydestä elinvoimaa Ilomantsiin": "K-FI-006d",
    "5:Aurinkosuo-investoinnit": "M-FI-17f1",
    "5:Läntisen Valkeasuon ennallistaminen": "K-FI-cb20",
    "5:Yhteistyöllä puhtia turvetuotantoalueiden ennallistamisiin Pohjois-Pohjanmaalla, Kainuussa ja Lapissa": "FI-03",
    "5:Kaakkois-Suomen ennallistamis- ja vesiensuojeluhanke, KAVE": "K-FI-e290",
    "5:Heinäpuron kunnostushanke": "K-FI-2fcc",
    "5:Turvetuotannosta poistuvien alueiden ennallistaminen ja kestävä jatkokäyttö Oulussa - TUPAS": "K-FI-3bb2",
    "5:Turvetuotantoalueiden palauttaminen suometsiksi (TUPSU) - kehittämishanke": "FI-07",
    "5:Turvetuotantoalueiden ennallistamisen ympäristövaikutusten seuranta ja arviointi - ENARI": "K-FI-6894",
    "5:Suokeidas - Turvetuotannosta monimuotoiseksi suoksi": "K-FI-06b9",
    "5:Turvesuot kosteikoiksi": "K-FI-6978",
    "5:Pohjois-Pohjanmaan ja Kainuun turvetuotantoalueiden ennallistaminen 2024-2026 - POPKA": "K-FI-9cd5",
    "5:Suovu – Turvetuotantoalueiden ympäristöturvallinen jatkokäyttö – Suovunselän valuma-alueella": "K-FI-b38f",
    "5:Aarreaitta – Kanasuon turvetuotantoalueen palauttaminen monihyötyiseksi kosteikoksi": "K-FI-b095",
    "5:Linttirämeen ennallistaminen": "K-FI-8d28",
    "5:Kovalansuon entisen turvetuotantoalueen vesiensuojelukosteikko": "K-FI-c4ea",
    "5:Suonpohjien paikkatietopohjainen jälkikäytön suunnittelu ja pilotointi": "FI-06",
    "5:Kokonaiskestäviä ratkaisuja käytöstä poistuneille turvemaille Etelä-Savossa (KORTES)": "K-FI-561d",
    "14:Atbalsts vēsturisko kūdras ieguves vietu revitalizācijai": "LV-02",
    "14:Pētniecībā un inovācijās balstīti risinājumi kūdras nozares virzībai uz klimatneitrālu ekonomiku, veicinot Latvijas dabas resursu ilgtspējīgu izmantošanu": "LV-01",
    "14:Purvu ekosistēmu atjaunošana ĪADT": "K-LV-cbb2",
    '14:Dabas lieguma "Sedas purvs" dabas aizsardzības plāna izstrāde': "K-LV-2fac",
    "14:Audžu uz kūdras augsnēm vētru bojājumu riska novērtēšanas rīka izstrāde": "K-LV-4390",
    "14:Siltumnīcefekta gāzu emisijas faktoru un lēmumu pieņemšanas atbalsta rīku izstrāde degradētu kūdrāju apsaimniekošanai pēc kūdras ieguves": "K-LV-74bd",
    "11:Kuivendatud, ammendatud ja hüljatud turbaalade korrastamine": "EE-02",
    "11:Soode kaitse ja taastamine II": "L-EE-89f5",
    "11:Soode kaitse ja taastamine II (Conservation and restoration of Mire Habitats - LIFE Mires Estonia)": "L-EE-89f5",
    "5:Kestävää kasvua Pohjois-Pohjanmaalle – vihreän siirtymän seurantajärjestelmä - investointi": "R-FI-7dd3",  # hankepari käsitellään yhtenä
    # 10.12.2026: seulotut automaattihaun rivit, jotka ovat jo aineistossa
    '5:Turvemaiden kestävän käytön osaamisklusterin aktivointi- ja koordinaatiohanke (TUKKA)': "FI-01",
    '5:TURBITS, Turvemaiden uudet viljelykasvit sekä biosivuvirrat:  Investointi arvoaineiden analytiikkaan': "K-FI-6f20",
    '5:Turvetuotantoalueiden palauttaminen suometsiksi (TUPSU) - investointihanke': "FI-07",
    '5:Aurinkosuo - Lyhytkiertoviljelyn ja aurinkovoimalan energiatuotos, kannattavuus ja ilmastovaikutukset turvetuotannosta poistetuilla suopohjilla Pohjois-Savossa': "M-FI-17f1",
    '5:Pohjois-Pohjanmaan turvetuotantoalueiden muokkaaminen monitavoitteisiksi kosteikkoalueiksi 2025-2026 - POPKA 2': "K-FI-665a",
    '5:Pirttinevan entisen turvetuotantoalueen ennallistamisen suunnitteluhanke': "K-FI-16d2",
    '23:FORest PEATland ecosystem assessment and targeted management for enhanced carbon sequestration, biodiversity and water quality': "A-EU-18f8",
    '23:REstoration of WETlands to minimise emissions and maximise carbon uptake – a strategy for long term climate mitigation': "A-EU-10ff",
    '23:SOCIO-ECONOMIC AND CLIMATE AND ENVIRONMENTAL ASPECTS OF PALUDICULTURE': "A-EU-1958",
    '23:Towards an Integrated Consistent European LULUCF Monitoring and Policy Pathway Assessment Framework.': "A-EU-e163",
    '23:WET HORIZONS - upgrading knowledge and solutions to fast-track wetland restoration across Europe': "A-EU-88ad",
    "27:Monimuotokosteikkojen vesistö- ja ilmastovaikutukset turvetuotannosta poistuneilla alueilla": "R-FI-e3a3",
    "27:Toimintamallit happamuuden ennakoimiseksi ja riskien hallitsemiseksi turvetuotantoalueilla": "K-FI-e8b3",
    "27:Työkaluja ja menetelmiä turvemaiden metsien käytön vesistö- ja ilmastovaikutusten torjuntaan": "K-FI-ceda",
    "5:Turvevapaa ruokaketju": "FI-08",  # sama SEAMKin hanke oli kahdesti (käsin kirjattu FI-08 ja EURA)
    "Our Moor Future Oldenburger Graben - Cooperative moorland in the Oldenburger Graben in Schleswig-Holstein for climate protection and agricultural added value": "X-DE-SH",
}

# Käsin tarkistetut teemat (ohittavat avainsanasäännöt)
THEME_OVERRIDE = {
    "Development of cloudberry propagation and cultivation technologies for recultivation of peat bogs by establishing commercial plantations": ["T1", "T3"],
    "Innovative Agrivoltaic System in a Blackberry Plantation on Peat Soil: Integration of Renewable Energy and Reduction of GHG Emissions": ["T1", "T6"],
    "Innovative organic fertilizer, containing microorganisms": ["T3"],
    "Waste-free recycling of coniferous green biomass in a biodegradable planter container system": ["T3"],
    "Agricultural land management planning for use in agriculture, forestry or agroforestry, based on agro-technological, economic, environmental and climate risk data": ["T2", "T6", "T8"],
    "Sustainable management of degraded organic soils: impact of legume and digestate use on carbon cycling and ecosystem in a long term tree plantating": ["T2", "T4", "T6"],
    "The Conservation of Breeding Curlew in Ireland": ["T5"],
    "Blackstairs farming Futures (BFF) Sustainable farming project in the Blackstairs Mountains": ["T2", "T5"],
    "A Sustainable Agricultural Plan for the MacGillycuddy Reeks - Conservation and restoration of Upland Habitat in the MacGillycuddy Reeks": ["T2", "T5"],
    "Inishowen Upland Farmers Project": ["T2", "T5"],
    "FloraGPT: Artificial intelligence- and sensor-controlled irrigation with a user-friendly interface for cultivation methods optimized for peat replacement": ["T3"],
    "Industrial raw material using bog sites – I-ROBI": ["T2", "T3"],
    "Towards a carbon-neutral research farm — Investment project (hitu-I)": ["T6"],
    "Towards a carbon-neutral research farm — Development project (hitu-D)": ["T6"],
    "Forest plan for responsible forest owners": ["T4", "T6", "T8"],
    "MEQAL-Methane Quantization and Localization": ["T6"],
    "Adapting composting technologies for the utilisation of plant biomass to meet the conditions of the European Green Deal in the areas of GHG reduction, environmental protection, and enhancement of soil fertility": ["T2", "T6"],
    # Ruotsi (lähteet 8 ja 9). Klimatskörd ja grundvattenreglering ovat rajatapauksia: maatalousmaan hiili ja vesitalous, ei nimetysti turvemaata.
    "Klimatskörd - samverkansmodell för ett cirkulärt ÖMS": ["T2", "T6", "T8"],
    "Land4Climate": ["T2", "T6"],
    "Fossil-free growing media": ["T3"],
    "Klimatanpassad grundvatten-reglering i norrländskt jordbruk": ["T2", "T6"],
    "Land-4-Climate": ["T2", "T6", "T8"],
    "Sopeutumiskeinoja mustaliuskealueiden maankäyttöön muuttuvassa ilmastossa (SOLMU)": ["T8"],
    "Turvevapaa ruokaketju": ["T1", "T3"],
    "ENNO - Ennallistamisosaamisen oppimisympäristö": ["T1", "T7"],
    "CircularGreens: From Waste to Soil, From Risk to Trust": ["T3"],
    "Kolsänksrätter med biokol": ["T6", "T8"],
    "Svensk klimatkompensation - jordbruket som kolsänka": ["T6", "T8"],
    "Vägval - odlingssystem på tre gårdar för jordhälsa, produktivitet och kolinlagring": ["T2", "T6"],
    "Deltagardrivet projekt rörande odlingssystem som gynnar markens jordhälsa, kolinlagring och produktionsförmåga": ["T2", "T6"],
}

# Maaperähankkeet, jotka eivät koske nimetysti turvemaata (rajaus = "maaperä", muut "turvemaa").
# Ne kuuluvat rajaukseen maaperän päästöjen, hiilensidonnan ja MRV:n vuoksi. Hakusivulla ne voi suodattaa erikseen.
MAAPERA = {
    "Soil Organic carbon and Land Use Mapping (SOLUM)": "maaperän hiilen kartoitus ja seuranta, ei turvemaihin rajattu",
    "AGRI-SOC: Evaluating Land Use and Land Management Impacts on Soil organic Carbon in Irish Agricultural Systems": "maaperän hiilen kartoitus ja seuranta, ei turvemaihin rajattu",
    "Proximal sensing for near real-time monitoring of soil organic carbon pools for climate smart management": "maaperän hiilen kartoitus ja seuranta, ei turvemaihin rajattu",
    "Bättre koll på markkolet – förbättrade provtagnings- och analysmetoder för ökad precision i övervakningen av markkol": "maaperän hiilen kartoitus ja seuranta, ei turvemaihin rajattu",
    "Peltomaan prosessit hiilensidontatoimien kohdentamisen pohjana": "kivennäis- ja eloperäisten peltomaiden hiilensidonta, ei turvemaihin rajattu",
    "EMP442 Mullaressursside säästlik kasutamine kliimamuutuste ajal": "maaperän mikrobit, hiili ja kasvihuonekaasut maankäytön muutoksissa",
    "Liblikõielisterikka rohusööda kestliku väärindamise teaduslikud alused muld–taim–silo tootmisahelas": "maaperä–kasvi–rehu-ketju",
    "Kaavoittajan karttatyökalu - Hiilikartta": "maankäytön muutosten vaikutus maaperän ja kasvillisuuden hiilivarastoon kaavoituksessa",
    "Kuntien mahdollisuudet käyttää maankäyttösektorin nettohiilinieluihin perustuvaa kompensointia": "maankäyttösektorin nielut ja kompensaatio",
    "Yhteisen tietopohjan kehittäminen maankäytön ja sen muutosten seurannalle": "maankäytön muutosten seuranta (LULUCF-raportointi)",
    "Ilmastotoimenpiteiden kokonaisvaltainen arviointi valuma-alueilla - Systeemianalyysillä kohti hiilineutraalia maankäyttöä": "valuma-aluetason maankäytön ilmastotoimet",
    "Sopeutumiskeinoja mustaliuskealueiden maankäyttöön muuttuvassa ilmastossa (SOLMU)": "maaperän haitta-aineriskit maankäytössä (mustaliuske) ja ilmastosopeutus",
    "Towards a carbon-neutral research farm — Investment project (hitu-I)": "maatilan päästöjen ja maaperän hiilen tutkimusinfrastruktuuri",
    "Towards a carbon-neutral research farm — Development project (hitu-D)": "maatilan päästöjen ja maaperän hiilen tutkimus",
    "Forest plan for responsible forest owners": "metsien hiilinielu ja maankäyttösektorin velvoitteet",
    "MEQAL-Methane Quantization and Localization": "metaanipäästöjen mittaus (MRV), mukana maatalous ja soiden ennallistaminen",
    "Adapting composting technologies for the utilisation of plant biomass to meet the conditions of the European Green Deal in the areas of GHG reduction, environmental protection, and enhancement of soil fertility": "maaperän KHK-päästöt ja kasvukunto",
    "Klimatskörd - samverkansmodell för ett cirkulärt ÖMS": "maatalousmaan hiilensidonta",
    "Klimatanpassad grundvatten-reglering i norrländskt jordbruk": "maatalousmaan vesitalous ja ilmastosopeutus",
    "Kolsänksrätter med biokol": "kivennäismaan hiilensidonta ja hiilimarkkina",
    "Svensk klimatkompensation - jordbruket som kolsänka": "kivennäismaan hiilensidonta ja hiilimarkkina",
    "Vägval - odlingssystem på tre gårdar för jordhälsa, produktivitet och kolinlagring": "maan kasvukunto ja hiilensidonnan mittaus",
    "Deltagardrivet projekt rörande odlingssystem som gynnar markens jordhälsa, kolinlagring och produktionsförmåga": "maan kasvukunto ja hiilensidonnan mittaus",
    "CircularGreens: From Waste to Soil, From Risk to Trust": "turpeen korvaaminen yksi tavoitteista, painopiste jätevirtojen maanparannuksessa",
    "Turbulent flux estimates of finite land use patches (eddy covariance)": "maaperän ja maankäytön kaasuvoiden mittausmenetelmä (MRV)",
    "NORTH-SOM - fate of soil organic matter in northern ecosystems": "pohjoisten maiden orgaanisen aineksen hajoaminen yleisesti",
}

# Euromäärät, joita ei voi tarkistaa lähteestä (sivulla summa kruunuina): jätetään tyhjiksi
BUDGET_UNVERIFIED = {"Kolsänksrätter med biokol", "Svensk klimatkompensation - jordbruket som kolsänka"}

# Organisaation tunnistus nimen osasta (taivutettu, pienet kirjaimet) → olemassa oleva tunniste
ORG_CONTAINS = [("silava", "silava"), ("latvijas universit", "lu"), ("lauksaimniecibas universit", "lbtu"),
                ("darzkopibas instit", "lathort"), ("agroresursu un ekonomikas", "arei"), ("teagasc", "teagasc"),
                ("green restoration ireland", "gri"), ("nature based agri", "nbas"), ("irish rural link", "irl"),
                ("umeras", "umeras"), ("helsingin yliopisto", "hy"), ("ita-suomen yliopisto", "uef"),
                ("luonnonvarakeskus", "luke"), ("seinajoen ammattikorkeakoulu", "seamk"), ("oulun yliopisto", "oy"),
                ("offis", "offis"), ("hochschule hannover", "hochschule-hannover"), ("biokunststoffe", "hochschule-hannover"),
                ("skogsstyrelsen", "skogsstyrelsen"), ("swedish forest agency", "skogsstyrelsen"),
                ("sveriges lantbruksuniversitet", "slu"), ("lulea tekniska universitet", "ltu"),
                # CORDISin ja OpenAIREn englanninkieliset viralliset nimet
                ("natural resources institute finland", "luke"), ("luonnonvarakeskus", "luke"),
                ("university of helsinki", "hy"), ("helsingin yliopisto", "hy"),
                ("university of eastern finland", "uef"), ("ita-suomen yliopisto", "uef"),
                ("university of oulu", "oy"), ("oulun yliopisto", "oy"),
                ("finnish environment institute", "syke"), ("suomen ymparistokeskus", "syke"),
                ("swedish university of agricultural sciences", "slu"), ("lulea university of technology", "ltu"),
                ("latvijas valsts mezzinatnes", "silava"), ("latvian state forest research", "silava"),
                ("university of latvia", "lu"), ("latvia university of life sciences", "lbtu"),
                ("university of galway", "galway"), ("national university of ireland galway", "galway"),
                ("trinity college dublin", "tcd"), ("universitat greifswald", "universitat-greifswald"),
                ("riigimetsa majandamise", "rmk"), ("seinajoen ammattikorkeakoulu", "seamk"),
                # LIFE-aineiston isoilla kirjaimilla ja englanniksi kirjoitetut nimet (24.11.2026)
                ("suomen metsakeskus", "metsakeskus"), ("finlands skogscentral", "metsakeskus"),
                ("metsahallitus", "metsahallitus"), ("metshallitus", "metsahallitus"), ("parks & wildlife finland", "metsahallitus"),
                ("ilmatieteen laitos", "il"), ("finnish meteorological institute", "il"), ("aalto-yliopisto", "aalto"),
                ("bord na mona", "bnm"), ("department of housing, local government", "dhlgh"),
                ("niedersachsischer landesbetrieb fur wasserwirtschaft", "nlwkn"), ("geologian tutkimuskeskus", "geologian-tutkimuskeskus"),
                ("jyvaskylan yliopisto", "jyvaskylan-yliopisto"), ("tapio oy", "tapio"),
                ("latvijas valsts mezi", "lvm"), ("eestimaa looduse fond", "elf"), ("estonian fund for nature", "elf"),
                ("tartu ulikool", "tartu-ulikool"), ("university of tartu", "tartu-ulikool"), ("eesti maaulikool", "eesti-maaulikool"),
                ("dabas aizsardzibas parvalde", "daba"), ("nature conservation agency", "daba")]

# Organisaatioksi tunnistettavat sanat; muut nimet tulkitaan henkilöiksi eikä niistä tehdä solmuja
ORG_WORDS = (r"universit|instit|silava|lvmi|\bsia\b|z/s|\bzs\b|biedrib|asociacij|fonds|centrs|saimnieciba|komercsabiedr|apvieniba|"
             r"\bmpks\b|\bapp\b|gmbh|e\.\s?v\.|\bug\b|\bgbr\b|\bltd\b|limited|\boy\b|oyj|cooperative|society|group|teagasc|"
             r"technology|hochschule|offis|\bkg\b|\bry\b|project|rural link|community|baumschul|beratungsring|dammtechnik|"
             r"biolat|gourmet|kolkanrinne|epira|\btmi\b|council|authority|agency|ministry|association|foundation|stiftung|landkreis|"
             r"forst|verband|nabu|bund |nlwkn|yliopisto|ammattikorkeakoulu|keskus|saatio|kaupunki|metsahallitus|\bab\b|\bas\b|"
             r"lansstyrelsen|skogsstyrelsen|riigimetsa|regions|pasvaldiba|departamentas|chambres|larenstein|kompetenzzentrum|peat ltd|"
             r"laitos|kuntayhtym|kommun|universitet|fond\b|forening|gate 21|sallskap|\bab\b|"
             r"rspb|broads|zid|archehof|schmedt|torfwerk|forstamt|landesforsten|moorverwaltung|fachzentrum|naturschutz|"
             r"department|coillte|teoranta|county|\bfund\b|\bpark\b|partnership|\bclg\b|\bsr\b|\bmtu\b|ministeerium|ministerium|"
             r"kaupunki|\bkunta\b|yhdistys|vesienhoito|kalastuskunta|micropolis|\bvtt\b|\bgtk\b|\bsyke\b|akademi|board|parvalde|vides|linnavalitsus|vallavalitsus|mittetulundus|sihtasutus|ulikool|keskkonnaamet|aktsiaselts|akciju sabiedr|pasvaldiba|planosanas")

# Konekäännösvirheiden korjaus (Kohesion englanninkielinen nimi → oikea nimi)
NAME_FIX = {
    "Ant restoration in Norrbotten County": "Myrrestaurering i Norrbottens län (MyreN) – soiden ennallistaminen",
    "Rewetting of the White Moore": "Wiedervernässung des Weißen Moores",
    "Rewetting “Dead Moor”": "Wiedervernässung des Toten Moores",
    "Optimisation of water balance in high bogs of the Dieph. Moor dropping": "Optimisation of water balance in high bogs of the Diepholzer Moorniederung",
    "Climate Tools – Climate Protection and Biodiversity of Diepholz Moor Lowing": "Climate Tools – Climate Protection and Biodiversity of the Diepholzer Moorniederung",
    "Planning for the renaturation of the rock moor": "Planning for the renaturation of the Steinmoor",
}

# Edunsaajan nimi → olemassa oleva organisaatiotunniste
ORG_ALIAS = {
    "helsingin yliopisto": "hy", "itä-suomen yliopisto": "uef", "luonnonvarakeskus": "luke", "luke luonnonvarakeskus": "luke",
    "seinäjoen ammattikorkeakoulu oy": "seamk", "oulun yliopisto": "oy", "university of oulu": "oy",
    "suomen metsäkeskus - finlands skogscentral": "metsakeskus", "suomen metsäkeskus": "metsakeskus",
    "nlwkn - niedersächsischer landesbetrieb für wasserwirtschaft, küsten- und naturschutz": "nlwkn",
    "nlwkn betriebsstelle süd, gb iv": "nlwkn", "nlwkn betriebsstelle brake-oldenburg": "nlwkn",
    'atvasināta publiska persona "latvijas valsts mežzinātnes institūts "silava""': "silava",
    "vidzemes plānošanas reģions": "lv-regions",
    "green restoration ireland cooperative society limited": "gri", "green restoration ireland cooperative society ltd": "gri",
    "suomen ympäristökeskus": "syke", "elinkeino-, liikenne- ja ympäristökeskusten kehittämis- ja hallintokeskus": "keha",
    "riigimetsa majandamise keskus": "rmk",
}

# Teemasäännöt: (teema, säännöllinen lauseke). Haetaan nimestä, kuvauksesta, tuotoksista ja hakusanasta.
THEME_RULES = [
    ("T1", r"peat (production|extraction)|extraction site|cutaway|cutover|after.?use|next land use|reuse of peat|historical peat|turvetuotan|leaving peat production|exhausted and abandoned|torvtäkt|efterbehandling|turbatootmi|ammendatud turba|jääksoo|kūdras ieguve|kūdras lauk|torfabbau|abtorf|suonpohja|turvetuotantoalue"),
    ("T2", r"agricultur|farm(?!ing ?of sphagnum)|grassland|grazing|suckler|cattle|sheep|underfloor irrigation|wet grassland|landscape management company|jordbruk|lantbruk|mulljord|vall\b|betes|maatalou|pelto|nurmi|säätösalaoj|põllumaj|lauksaimn|landwirt|grünland|moorgrünland|grundvatten|unterflur"),
    ("T3", r"paludicult|sphagnum|peat moss|growing media|peat.?(free|replace|substitut|alternative)|substrate|biochar|cattail|biomass|compost|straw|bark|horticultur|new cultivated plants|moos|torvfri|odlingssubstrat|vitmossa|kosteikkoviljel|rahkasammal|kasvualust|turpeen korva|paludikult|torfersatz|torffrei|torfmoos|rohrkolben|substrāt|sfagn|dzērven|mellen|jõhvika|mustika"),
    ("T4", r"peatland forest|forest management|logging|forestry|forest soil|baltic forests|drained forest|ditch.{0,20}forest|soft lands|storm damage|skogsdikning|dikesrensning|skogsbruk|suomets|kunnostusoj|jatkuvapeitt|metsätalou|metsandus|mežsaimn|moorwald|forstwirt"),
    ("T5", r"natura|nature reserve|nature management|sacs?\b|raised bog|blanket bog|high (moor|bog)|hill moor|slope moor|mire restoration|bog ecosystem|biodiversity|habitat|rewetting|renaturation|wetting|area protection|land protection|bird protection|peat fire|restor|återvätning|restaurering|myr\b|mosse|naturreservat|ennallista|soiden suojelu|sootaastami|raba|purvu atjauno|renaturaliz|wiedervernäss|renaturier|hochmoor|7110|7120|7130|7140|91d0"),
    ("T6", r"greenhouse|\bghg\b|emission|carbon|methane|climate (protection|donation|tools)|co2|water levels?|monitoring|växthusgas|kolinlagring|kolsänka|kasvihuonekaasu|hiilinielu|hiilensid|maankäyttösektor|kasvuhoonegaas|süsinik|siltumnīcefekta|oglekļa|zizimm|treibhausgas|kohlenstoff|lulucf|soil carbon|carbon farming|carbon sequestration|carbon credit|mrv|nitrous oxide|n2o|kolsänk|hiiliviljel|maaperän hiil|bodenkohlenstoff|humusaufbau"),
    ("T7", r"network|competence cent|knowledge|information system|cooperation|collaborative|research for moor|policies|samverkan|nätverk|verkosto|osaamiskesk|koostöö|sadarbīb|kompetenz|netzwerk"),
    ("T8", r"landowner|land.?use plan|livelihood|stakeholder|business|carbon market|decision|area concept|meanings|priorities|care and development concept|just transition|vitality|markägare|maanomista|metsänomista|maankäytön suunnit|maaomanik|zemes īpašniek|flächeneigentüm|landnutzungsplan"),
]


def _slug(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40]


def _num(v):
    try:
        return round(float(str(v).replace(" ", "").replace(",", "."))) if str(v).strip() else None
    except ValueError:
        return None


def _fold(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def org_of(who):
    """Palauttaa (tunniste, nimi) organisaatiolle tai None, jos merkintä on pelkkä henkilö.
    Käsittelee muodot "Henkilö, Organisaatio", "Organisaatio (Henkilö)" ja "Organisaatio, Henkilö"."""
    who = re.sub(r"\s*\([^)]*\)", lambda m: "" if not re.search(ORG_WORDS, _fold(m.group(0))) else m.group(0), who.strip())
    parts = [p.strip(" ;") for p in re.split(r",(?![^(]*\))", who) if p.strip(" ;")]
    cands = [p for p in parts if re.search(ORG_WORDS, _fold(p))]
    if not cands:
        return None
    name = cands[0].strip().strip('"').strip()
    m = re.match(r"^(.*?)\s*\((.+)\)$", name)
    if m and re.search(ORG_WORDS, _fold(m.group(2))) and not re.search(ORG_WORDS, _fold(m.group(1))):
        name = m.group(2)
    f = _fold(name)
    name = re.sub(r"[\s,]+(oy|oyj|ab|gmbh|ltd|limited|ry|as|sia|e\.\s?v\.)\.?$", "", name, flags=re.I).strip() or name
    for sub, oid in ORG_CONTAINS:
        if sub in f:
            return oid, name
    oid = ORG_ALIAS.get(name.lower()) or ORG_ALIAS.get(who.strip().lower())
    return (oid or _slug(_org_name(name))), _org_name(name)


def _period(s):
    m = re.search(r"(20\d\d)-(20\d\d)", s or "")
    return f"{m.group(1)}–{m.group(2)[2:]}" if m else (s or "")


def _fund(row):
    if "Interreg" in row["ohjelmakausi"] or "Interreg" in row["kuvaus"]:
        return "Interreg"
    return {"EAKR": "EAKR", "JTF": "JTF", "KF": "KF", "ESR+": "ESR+"}.get(row["rahasto"], row["rahasto"])


# Monen maan Interreg-hankkeet: maa = johtavan edunsaajan maa, jos se on rajauksessa; muuten "EU"
COUNTRY_OVERRIDE = {
    "MEQAL-Methane Quantization and Localization": "FI",
    "PRESERVE: Protection and REStoration of peatland biodiversity, and Ecosystem seRVicEs in Natura 2000 areas": "FI",
    "Smart Carbon Farming": "DE-NI",
    "CircularGreens: From Waste to Soil, From Risk to Trust": "SE",
    "Improving cross border cooperation in the field of peat fire prevention and response": "LV",
    "Collaborative Action for the Natural Network": "IE",
    "Co-operation Across Borders for Biodiversity": "IE",
}


# Organisaation maa nimen perässä: "University of Oulu (FI)" tai "Teagasc (Ireland)"
CC_SUFFIX = re.compile(r"\s*\((FI|SE|EE|LV|IE|DE-NI|DE-SH|Finland|Sweden|Estonia|Latvia|Ireland|Suomi|Ruotsi|Viro|Irlanti)\)\s*$")


def _cc(s):
    return COUNTRY_MAP.get(s, s)


def _country(row):
    name = row["hanke_nimi"].strip()
    if row["maa"].strip() in ("FI", "SE", "EE", "LV", "IE", "DE-NI", "DE-SH", "EU", "DE"):
        return row["maa"].strip()
    for k, v in COUNTRY_OVERRIDE.items():
        if name.startswith(k):
            return v
    cs = [x.strip() for x in row["maa"].split(";") if x.strip()]
    if len(cs) == 1 and cs[0] in COUNTRY_MAP:
        return COUNTRY_MAP[cs[0]]
    return "EU"


def org_type(n):
    """Organisaatiotyyppi nimen perusteella (tarkistettava)."""
    f = unicodedata.normalize("NFKD", n.lower())
    f = "".join(c for c in f if not unicodedata.combining(c))
    if re.search(r"ammattikorkeakoulu|university of applied|hochschule", f): return "amk"
    if re.search(r"yliopisto|universit|teknillinen", f): return "yliopisto"
    if re.search(r"ymparistokeskus|tutkimuskeskus|institut|fachzentrum|kompetenzzentrum|\btapio\b", f): return "tutkimuslaitos"
    if re.search(r"saatio|stiftung|\bry\b|e\.\s?v\.|nabu|bund fur|rspb|association|yhdistys|luontokollektiivi|luonnonsuojelupiiri", f): return "jarjesto"
    if re.search(r"\boy\b|oyj|\bltd\b|gmbh|\bas\b|archehof|schmedt|nursery|latvijas valsts mezi|power", f): return "yritys"
    return "viranomainen"


def _org_name(n):
    n = n.strip()
    return n.title() if n.isupper() else n


# KIK (11) ja ESfondi (14): rivit, joissa ei ole turve- tai suosanaa, ovat maaperähankkeita (metsien hiilitase, kuivatus, KHK-inventaario)
_PEAT_RX = re.compile(r"turve|turpe|\bsuo|soiden|peat|\bmoor|torf|\btorv|myr|\bfen|turba|turvas|\bsoo|soode|soomets|kõdusoo|jääksoo|raba|madalso|allikaso|kūdr|purv|organisk|organogen|peat|bog\b|mire|märgal", re.I)


def _soil_only(row):
    """KIK, ESfondi ja seulotut automaattihaun rivit: ilman turve- tai suosanaa maaperähanke."""
    seulottu = "seulottu" in row.get("_file", "")
    return (row["lahde"].strip() in ("11", "14") or seulottu) and not _PEAT_RX.search(" ".join([row["hanke_nimi"], row["kuvaus"], row["tuotokset"]]))


def _themes(text):
    t = text.lower()
    found = [k for k, rx in THEME_RULES if re.search(rx, t)]
    if not found:
        found = ["T5"] if re.search(r"bog|moor|mire|suo|purv|myr|soo\b|raba", t) else ["T1"]
    return found


def _evidence(row):
    out = row["tuotokset"]
    if re.search(r"\d[\d ,.]*\s*(ha\b|hectare|hehtaari|%|conservation action plans)", out, re.I):
        return 2
    return 1 if (out.strip() or row["kuvaus"].strip()) else 0


# EUR/SEK-vuosikeskikurssit (SEK per 1 EUR), EKP:n viitekurssien keskiarvot, Deutsche Bundesbank (wk1e1213).
# Kuluvan vuoden puuttuessa käytetään viimeisintä koko vuoden keskikurssia.
EUR_SEK = {2014: 9.0985, 2015: 9.3535, 2016: 9.4689, 2017: 9.6351, 2018: 10.2583, 2019: 10.5891, 2020: 10.4848,
           2021: 10.1465, 2022: 10.6296, 2023: 11.4788, 2024: 11.4325, 2025: 11.0663}
_SEK_NUM = r"(\d[\d\s.,]*\d|\d)"


def _sek_amounts(text):
    """Kruunumäärät kuvauksesta: (kokonais, EU-osuus) kruunuina tai None."""
    t = text.replace("\u00a0", " ")
    def num(s, mult=1):
        s = s.strip().replace(" ", "")
        if "," in s and "." not in s and len(s.split(",")[-1]) <= 2:
            s = s.replace(",", ".")
        s = s.replace(",", "")
        try:
            return round(float(s) * mult)
        except ValueError:
            return None
    total = eu = None
    m = re.search(r"(?:total kostnad|totalt|total budget)\s*:?\s*SEK\s*" + _SEK_NUM, t, re.I)
    if m:
        total = num(m.group(1))
    m = re.search(r"(?:\bEU\b|beviljat EU|EU-stöd)\s*:?\s*SEK\s*" + _SEK_NUM, t, re.I)
    if m:
        eu = num(m.group(1))
    if total is None:
        m = re.search(r"budget\s*:?\s*(\d+(?:[,.]\d+)?)\s*(miljoner|milj\.?|mkr)\s*(kr|kronor)?", t, re.I)
        if m:
            total = num(m.group(1), 1_000_000)
    if total is None:
        m = re.search(r"budget\s*:?\s*(\d+(?:[,.]\d+)?)\s*tkr", t, re.I)
        if m:
            total = num(m.group(1), 1_000)
    if total is None:
        m = re.search(r"SEK\s*" + _SEK_NUM, t)
        if m:
            total = num(m.group(1))
    return (total, eu) if total or eu else None


def _sek_to_eur(sek, year):
    y = year if year in EUR_SEK else max(k for k in EUR_SEK if k <= year) if year and year > min(EUR_SEK) else min(EUR_SEK)
    return round(sek / EUR_SEK[y]), y


PUB_FIELDS = ["hanke_id", "otsikko", "tekijat", "vuosi", "tyyppi", "julkaisija", "doi", "url", "avoin", "lahde", "haettu"]
PUB_TYPES = {"vertaisarvioitu", "raportti", "aineisto", "ammattijulkaisu", "opinnäyte", "konferenssiabstrakti", "muu"}


def load_pubs(known_projects):
    """Tarkistetut julkaisut kansiosta hakulahteet/tulokset/julkaisut/ (muoto: julkaisupohja.csv)."""
    out = []
    for f in sorted((RESULTS / "julkaisut").glob("*.csv")):
        with open(f, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                pid = r["hanke_id"].strip()
                if pid not in known_projects:
                    raise SystemExit(f"{f.name}: tuntematon hanke_id {pid!r}")
                typ = r["tyyppi"].strip().lower() or "muu"
                if typ not in PUB_TYPES:
                    raise SystemExit(f"{f.name}: tuntematon tyyppi {typ!r} ({sorted(PUB_TYPES)})")
                doi = r["doi"].strip().removeprefix("https://doi.org/")
                key = doi or r["url"].strip() or r["otsikko"].strip()
                out.append(dict(id="J-" + hashlib.sha1(key.encode()).hexdigest()[:6], project=pid, hub=None,
                                year=int(r["vuosi"]) if r["vuosi"].strip().isdigit() else None, type=typ, verified=True,
                                authors=r["tekijat"].strip(), title=r["otsikko"].strip(), venue=r["julkaisija"].strip(),
                                themes=[], url=f"https://doi.org/{doi}" if doi else r["url"].strip(),
                                open_access=r["avoin"].strip().lower() in ("kyllä", "kylla", "yes", "true", "1"),
                                source=r["lahde"].strip(), imported_from=f.name))
    return out


def load():
    """Palauttaa (uudet hankkeet, uudet organisaatiot, osallistumiset, täydennykset, poistetut)."""
    rows = []
    for f in sorted(RESULTS.glob("*.csv")):
        with open(f, encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                r["_file"] = f.name
                rows.append(r)

    removed, enrich, groups = [], {}, {}
    for r in rows:
        name = r["hanke_nimi"].strip()
        mkey = f"{r['lahde'].strip()}:{name}"
        if name in EXCLUDE:
            if any(x["name"] == name for x in removed):
                continue
            removed.append(dict(id=f"kohesio:{_slug(name)}", name=name, reason=EXCLUDE[name]))
            continue
        if _country(r) in EXCLUDE_COUNTRY and name not in MATCH_EXISTING and mkey not in MATCH_EXISTING:
            removed.append(dict(id=f"rajattu:{_slug(name)}", name=name, reason=EXCLUDE_COUNTRY[_country(r)]))
            continue
        if mkey in MATCH_EXISTING or name in MATCH_EXISTING:
            enrich.setdefault(MATCH_EXISTING.get(mkey) or MATCH_EXISTING[name], []).append(r)
            continue
        key = (name, r["ohjelmakausi"])
        groups.setdefault(key, []).append(r)

    projects, orgs, part = [], {}, []
    # Jos usea hanke jakaa saman (yleisen hakusivun) osoitteen, tiivisteeseen lisätään nimi
    url_n = {}
    for rs in groups.values():
        url_n[rs[0]["url"]] = url_n.get(rs[0]["url"], 0) + 1
    used_ids = set()
    for (name, _), rs in sorted(groups.items(), key=lambda kv: (_country(kv[1][0]), kv[0][0])):
        r0 = rs[0]
        c = _country(r0)
        # Pysyvä tunniste: lähde + maa + tiiviste hankesivun osoitteesta (ei muutu, kun aineistoa lisätään)
        _h = hashlib.sha1((r0['url'] if url_n[r0['url']] == 1 else r0['url'] + '|' + name).encode()).hexdigest()
        pid = f"{SOURCE_PREFIX.get(r0['lahde'].strip(), 'H')}-{c}-{_h[:4]}"
        if pid in used_ids:  # 4 merkin tiiviste törmää harvoin: vain törmäävä saa pidemmän (aiemmat tunnisteet pysyvät)
            pid = f"{SOURCE_PREFIX.get(r0['lahde'].strip(), 'H')}-{c}-{_h[:8]}"
        used_ids.add(pid)
        text = " ".join([name, r0["kuvaus"], r0["tuotokset"], r0["hakusana"]])
        budgets = [None if name in BUDGET_UNVERIFIED else _num(r["budjetti_eur"]) for r in rs]
        eus = [None if name in BUDGET_UNVERIFIED else _num(r["eu_osuus_eur"]) for r in rs]
        currency_note = ""
        if not any(budgets) and c in ("SE", "EU"):
            sek = _sek_amounts(" ".join(r["kuvaus"] for r in rs))
            if sek:
                y0 = int(r0["alku"][:4]) if r0["alku"][:4].isdigit() else (int(r0["loppu"][:4]) if r0["loppu"][:4].isdigit() else None)
                parts = []
                if sek[0]:
                    eur, yr = _sek_to_eur(sek[0], y0)
                    budgets = [eur]
                    parts.append(f"kokonaisbudjetti {sek[0]:,} SEK".replace(",", " "))
                if sek[1]:
                    eur, yr = _sek_to_eur(sek[1], y0)
                    eus = [eur]
                    parts.append(f"EU-osuus {sek[1]:,} SEK".replace(",", " "))
                currency_note = f"Muunnettu euroiksi: {', '.join(parts)}; EKP:n vuoden {yr} keskikurssi {EUR_SEK[yr]} SEK/EUR."
        _lo = org_of(r0["toteuttaja"])
        lead = _lo[1] if _lo else _org_name(r0["toteuttaja"])
        others = sorted({(org_of(r["toteuttaja"]) or (None, _org_name(r["toteuttaja"])))[1] for r in rs[1:]} - {lead})
        # Monen maan hankkeissa partnereista otetaan mukaan ne, joiden maa on merkitty ("Nimi (FI)")
        partners_listed = [p.strip() for p in r0["partnerit"].split(";") if p.strip() and (c != "EU" or CC_SUFFIX.search(p))]
        projects.append(dict(
            id=pid, country=c, region=r0["alue"] or ("useita maita" if c == "EU" else ""), fund=_fund(r0),
            period=_period(r0["ohjelmakausi"]) or ("2021–27" if r0["loppu"][:4].isdigit() and int(r0["loppu"][:4]) >= 2024 else ""), name=NAME_FIX.get(name, name),
            lead=lead + (f" + {len(others)} muuta edunsaajaa" if others else ""),
            start=int(r0["alku"][:4]) if r0["alku"][:4].isdigit() else None,
            end=int(r0["loppu"][:4]) if r0["loppu"][:4].isdigit() else None,
            eur_total=sum(b for b in budgets if b) or None, eur_eu=sum(e for e in eus if e) or None,
            themes=THEME_OVERRIDE.get(name) or _themes(text), auto_themes=name not in THEME_OVERRIDE, outputs=r0["tuotokset"] or r0["kuvaus"], description=" ".join(dict.fromkeys(r["kuvaus"].strip() for r in rs if r["kuvaus"].strip())),
            evidence=_evidence(r0), url=r0["url"], urls=[r["url"] for r in rs],
            programme=r0["ohjelmakausi"], imported_from=r0["_file"], currency_note=currency_note, acronym=r0.get("lyhenne", "").strip(), rajaus="maaperä" if name in MAAPERA or _soil_only(r0) else "turvemaa", rajaus_peruste=MAAPERA.get(name, "") or ("ei turvemaamainintaa: metsien tai peltojen hiili, kuivatus tai KHK-inventaario" if _soil_only(r0) else ""),
            partners_note="; ".join(p for p in [r0["partnerit"]] if p) if c == "EU" else ""))
        for i, who in enumerate([r["toteuttaja"] for r in rs] + partners_listed):
            if not who.strip():
                continue
            m = CC_SUFFIX.search(who)
            occ = _cc(m.group(1)) if m else (c if c != "EU" else "")
            o = org_of(CC_SUFFIX.sub("", who) if m else who)
            if not o:
                continue  # henkilö: ei solmua
            oid, oname = o
            orgs.setdefault(oid, dict(id=oid, name=oname, country=occ, type=org_type(oname)))
            role = "edunsaaja" if i < len(rs) else "partneri"
            url = rs[i]["url"] if i < len(rs) else r0["url"]
            if (oid, pid) not in {(p[0], p[1]) for p in part}:
                part.append((oid, pid, role, url))
    return projects, list(orgs.values()), part, enrich, removed
