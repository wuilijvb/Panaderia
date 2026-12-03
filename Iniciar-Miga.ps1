$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$migaPhp = Get-Command php -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -First 1
if (-not $migaPhp) {
    foreach ($candidate in @((Join-Path $PSScriptRoot '..\..\..\php\php.exe'),'C:\xampp\php\php.exe','C:\xamppp\php\php.exe')) {
        if (Test-Path -LiteralPath $candidate) { $migaPhp = (Resolve-Path -LiteralPath $candidate).Path; break }
    }
}
if (-not $migaPhp) { throw 'No se encontró PHP. Instala XAMPP o agrega PHP al PATH.' }
Write-Host 'Miga: http://127.0.0.1:8087/ - Ctrl+C para detener.'
Start-Process 'http://127.0.0.1:8087/'
& $migaPhp -S 127.0.0.1:8087 router.php
