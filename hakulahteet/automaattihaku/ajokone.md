# Oma GitHub-ajokone

Osa lähteistä ei vastaa GitHubin palvelimille, mutta toimii tavallisesta suomalaisesta verkosta. Ne haetaan ylläpitäjän omalla Windows-koneella GitHub Actionsin ajokoneella (self-hosted runner). Haku käynnistyy GitHubista maanantaisin, pyynnöt lähtevät omasta verkosta, ja tulokset tulevat pull requestina samaan tapaan kuin yleisessä automaattihaussa.

| Lähde | Skripti | Miksi omalla koneella |
|---|---|---|
| 3 LIFE Public Database | `scripts/haku/life.py` | EU:n LIFE-palvelin ei vastaa GitHubin palvelimille (aikakatkaisu) |

Tarkistettu 8.12.2026 eikä lisätty ajokoneelle: EURA 2014 (lähde 24) ei vastaa enää lainkaan, Kohesio (lähde 1) palautti virheen myös selaimessa ja mmm.fi:n hankesivuja (lähteet 26 ja 28) ei saatu auki. Ne lisätään, kun sivut toimivat.

## Asennus (kerran)

1. Avaa GitHubissa **joriim/Turverkko → Settings → Actions → Runners → New self-hosted runner → Windows**. Kopioi sivun `config.cmd`-komennosta `--token`-arvo (voimassa tunnin).
2. Lataa `scripts/ajokone/asenna-ajokone.ps1` ja aja PowerShellissä järjestelmänvalvojana:
   `powershell -ExecutionPolicy Bypass -File asenna-ajokone.ps1 -Token <token>`
3. Tarkista, että ajokone näkyy Runners-sivulla tilassa Idle, ja käynnistä **Actions → Automaattihaku omalla koneella → Run workflow**.

Skripti asentaa tarvittaessa Pythonin ja Gitin (winget), lataa ajokoneen kansioon `C:\actions-runner-turverkko` ja asentaa sen Windows-palveluksi tunnisteella `turverkko`. Kone ajaa hakuja vain silloin, kun se on päällä; ajastettu ajo odottaa koneen käynnistymistä enintään vuorokauden.

## Turvallisuus

Repo on julkinen, joten ajokone pitää rajata huolella:
- Vain työnkulku `automaattihaku-oma-kone.yml` käyttää tunnistetta `turverkko`, ja se käynnistyy vain ajastuksesta tai käsin, ei pull requestista.
- Aseta **Settings → Actions → General → Fork pull request workflows from outside collaborators: Require approval for all outside collaborators**. Muuten ulkopuolisen pull requestin muokattu työnkulku voisi yrittää ajaa koodia koneellasi.
- Ajokone toimii palveluna omalla tunnuksellaan (NETWORK SERVICE) eikä näe käyttäjäkansioitasi.
- Poisto: Runners-sivulla **Remove**, ja kansiossa `C:\actions-runner-turverkko` komento `.\config.cmd remove --token <token>`.
