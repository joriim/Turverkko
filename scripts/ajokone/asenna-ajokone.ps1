<#
Turverkon oma GitHub-ajokone (self-hosted runner) Windowsille.

Käyttö (PowerShell järjestelmänvalvojana):
  1. GitHub: repo joriim/Turverkko → Settings → Actions → Runners → New self-hosted runner → Windows.
     Kopioi sivulta config-komennon --token-arvo (voimassa tunnin).
  2. Aja tämä skripti:  powershell -ExecutionPolicy Bypass -File asenna-ajokone.ps1 -Token <token>

Skripti asentaa Pythonin (jos puuttuu), lataa GitHub Actions -ajokoneen uusimman version kansioon
C:\actions-runner-turverkko, rekisteröi sen tunnisteella "turverkko" ja asentaa sen Windows-palveluksi,
joka käynnistyy koneen mukana. Poisto: kansiossa  .\config.cmd remove --token <poistotoken>
#>
param(
    [Parameter(Mandatory = $true)][string]$Token,
    [string]$Folder = "C:\actions-runner-turverkko",
    [string]$Name = "$env:COMPUTERNAME-turverkko"
)
$ErrorActionPreference = "Stop"

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Aja PowerShell järjestelmänvalvojana (palvelun asennus vaatii sen)."
}

# Python: työnkulku ajaa skriptit komennolla py -3
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    Write-Host "Asennetaan Python 3.12 (winget)..."
    winget install --id Python.Python.3.12 -e --accept-package-agreements --accept-source-agreements --scope machine
}
# Git: checkout ja pull request tarvitsevat sen
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Asennetaan Git (winget)..."
    winget install --id Git.Git -e --accept-package-agreements --accept-source-agreements --scope machine
}

$rel = Invoke-RestMethod -Uri "https://api.github.com/repos/actions/runner/releases/latest" -Headers @{ "User-Agent" = "Turverkko" }
$asset = $rel.assets | Where-Object { $_.name -like "actions-runner-win-x64-*.zip" } | Select-Object -First 1
New-Item -ItemType Directory -Force -Path $Folder | Out-Null
Set-Location $Folder
Write-Host "Ladataan $($asset.name)..."
Invoke-WebRequest -Uri $asset.browser_download_url -OutFile runner.zip
Expand-Archive -Path runner.zip -DestinationPath $Folder -Force
Remove-Item runner.zip

.\config.cmd --unattended --url https://github.com/joriim/Turverkko --token $Token --name $Name `
    --labels turverkko --work _work --runasservice --replace
Write-Host ""
Write-Host "Valmis. Tarkista: GitHub → Settings → Actions → Runners: $Name näkyy tilassa Idle."
Write-Host "Kokeile: Actions → 'Automaattihaku omalla koneella' → Run workflow."
