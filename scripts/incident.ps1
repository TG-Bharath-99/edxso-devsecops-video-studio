$ErrorActionPreference="Stop"
$stack=@('-p','edxso_studio')
$prom=9098
$am=9093
if($env:STUDIO_CHECK -eq '1'){
 $stack=@('-p','edxso_validation','--env-file','.tools/validation.env','-f','docker-compose.yml','-f','tests/validation.yml')
 $prom=9198
 $am=9193
}
function Read-Journey {
 (Invoke-RestMethod "http://127.0.0.1:$prom/api/v1/query?query=studio_journey").data.result[0].value[1]
}
function Read-Alarm {
 (Invoke-RestMethod "http://127.0.0.1:$am/api/v2/alerts").labels.alertname -contains 'JourneyBroken'
}
if((Read-Journey) -ne '1' -or (Read-Alarm)){throw "Wait for healthy browser and cleared alarm"}
docker compose @stack exec -T probe touch /tmp/broken
if($LASTEXITCODE){throw "Probe unavailable"}
$begin=Get-Date
try{
 for($n=0;$n -lt 60;$n++){
  if(Read-Alarm){
   "Browser-only generation blocked at $($begin.ToString('o')). Alertmanager observed after $([int]((Get-Date)-$begin).TotalSeconds)s" | Tee-Object evidence/monitoring/timing.txt
   node scripts/browser.cjs alert
   return
  }
  Start-Sleep 5
 }
 throw "No alarm after five minutes"
}finally{docker compose @stack exec -T probe unlink /tmp/broken}
