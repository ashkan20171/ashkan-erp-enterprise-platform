param([string]$OutputDir = ".\backups")
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
$stamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$file = Join-Path $OutputDir "ashkanerp-$stamp.dump"
pg_dump -Fc -f $file $env:ASHKANERP_DATABASE_URL
if ($LASTEXITCODE -ne 0) { throw "pg_dump failed" }
Get-FileHash $file -Algorithm SHA256 | Format-List
Write-Host "Backup created: $file"
