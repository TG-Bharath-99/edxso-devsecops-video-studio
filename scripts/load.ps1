param([ValidateSet("before","after","release")][Parameter(Mandatory)][string]$Label,[switch]$Validation)
$network='edxso_studio_edge'
$stack=@('-p','edxso_studio')
if($Validation){
 $network='edxso_validation_edge'
 $stack=@('-p','edxso_validation','--env-file','.tools/validation.env','-f','docker-compose.yml','-f','tests/validation.yml')
}
$run = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
$folder = "evidence/load-tests"
docker run --rm --network $network -e RUN=$run -v "${PWD}/tests/load:/tests:ro" -v "${PWD}/$folder`:/out" grafana/k6:1.2.3 run --quiet -e LABEL=$Label /tests/studio.js 2>&1 | Out-File "$folder/$Label.txt" -Encoding utf8
if($LASTEXITCODE){ Get-Content "$folder/$Label.txt" -Tail 12; exit 1 }
$sql = "select now(),count(*),count(*) filter(where status='pending'),count(*) filter(where status='processing'),count(*) filter(where status='completed'),count(*) filter(where status='failed'),round(avg(extract(epoch from finished-created)),2),round(max(extract(epoch from finished-created)),2),round(extract(epoch from max(created)-min(created)),4) from jobs join users on users.id=uid where name like 'load\_${run}\_%'"
"timestamp,total,pending,processing,completed,failed,mean_seconds,max_seconds,arrival_span" | Set-Content "$folder/$Label.csv" -Encoding ascii
for($i=0;$i -lt 100;$i++){
 $line=docker compose @stack exec -T db psql -U postgres -At -F ',' -c $sql
 $line | Add-Content "$folder/$Label.csv" -Encoding ascii
 if(($line -split ',')[4] -eq '50'){break}
 Start-Sleep 5
}
Get-Content "$folder/$Label.csv" -Tail 2
