$ErrorActionPreference = 'Stop'
# Resuelve la URL incluso si se mueve la carpeta dentro de htdocs.
$migaFolder = Get-Item -LiteralPath $PSScriptRoot
$migaAncestor = $migaFolder.Parent
while ($migaAncestor -and $migaAncestor.Name -ne 'htdocs') { $migaAncestor = $migaAncestor.Parent }
if (-not $migaAncestor) { throw 'Extrae la carpeta del programa dentro de htdocs de XAMPP.' }
$migaRelative = $migaFolder.FullName.Substring($migaAncestor.FullName.Length).TrimStart('\')
$migaUrlPath = ($migaRelative.Split('\') | ForEach-Object { [Uri]::EscapeDataString($_) }) -join '/'
$migaUrl = "http://localhost/$migaUrlPath/"
try {
    $null = Invoke-WebRequest -Uri $migaUrl -UseBasicParsing -TimeoutSec 5
} catch {
    Write-Host 'Activa Apache con el boton Start del panel de XAMPP y vuelve a abrir este archivo.'
    $migaControl = Join-Path $migaAncestor.Parent.FullName 'xampp-control.exe'
    if (Test-Path -LiteralPath $migaControl) { Start-Process -FilePath $migaControl -WindowStyle Normal }
    exit 1
}
Start-Process $migaUrl
