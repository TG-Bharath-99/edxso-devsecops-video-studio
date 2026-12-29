$ErrorActionPreference="Stop"
$baseline=Import-Csv evidence/load-tests/before.csv
if($baseline[-1].completed -ne '50'){throw "Wait for baseline completion"}
$env:SLOTS='12'
docker compose up -d --no-deps --no-build worker
if($LASTEXITCODE){throw "Worker update failed"}
Start-Sleep 10
./scripts/load.ps1 after
