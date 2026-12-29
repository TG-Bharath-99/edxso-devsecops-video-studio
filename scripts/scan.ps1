param([ValidateSet("edxso_studio","edxso_validation")][string]$ProjectName="edxso_studio")
New-Item -ItemType Directory -Force .tools | Out-Null
$failed=$false
foreach($name in 'api','frontend','probe'){
 $project=if($name -eq "api"){"edxso_studio"}else{$ProjectName}
 docker image save -o ".tools/$name.tar" "$project-$name"
 if($LASTEXITCODE){throw "Export failed"}
 docker run --rm -v "${PWD}/.tools/$name.tar`:/image.tar:ro" -v edxso_studio_trivy:/root/.cache/trivy aquasec/trivy@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 image --input "/image.tar" --scanners vuln --severity HIGH,CRITICAL --no-progress --exit-code 1 2>&1 | Out-File -Encoding utf8 "evidence/scans/$name.txt"
 $status=$LASTEXITCODE
 Write-Output "$name Trivy status $status"
 if($status){$failed=$true}
}

if($failed){throw "Check image scan reports"}
