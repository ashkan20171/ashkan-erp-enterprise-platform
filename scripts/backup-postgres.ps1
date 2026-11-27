param([string]$BackupDir = ".\backups")
if (-not $env:POSTGRES_PASSWORD) { throw "Set POSTGRES_PASSWORD" }
New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$stamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$file = Join-Path $BackupDir "ashkanerp_$stamp.sql"
$env:PGPASSWORD = $env:POSTGRES_PASSWORD
& pg_dump -h ($env:POSTGRES_HOST ?? "localhost") -p ($env:POSTGRES_PORT ?? "5432") -U ($env:POSTGRES_USER ?? "ashkanerp") -d ($env:POSTGRES_DB ?? "ashkanerp") -f $file
Write-Host "Backup created: $file"
