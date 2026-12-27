param([ValidateSet('demo','live')][string]$Mode='demo',[string]$Topic='')
$ErrorActionPreference='Stop'
function Invoke-RoleDocker {
    & docker @args
    if ($LASTEXITCODE -ne 0) {throw "Docker failed ($LASTEXITCODE). See message above."}
}
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dash=Join-Path $root 'src\streaming\dashboard'
if ($Mode -eq 'live' -and $Topic -notmatch '^[a-zA-Z0-9_-]+$') {throw 'Provide -Topic for live mode.'}
$remote='/root/tantan/role4'
Invoke-RoleDocker exec hadoop-master mkdir -p "$remote/scripts/jobs" "$remote/src/streaming" "$remote/tests/streaming"
foreach ($rel in @('scripts/jobs/submit-streaming.sh','src/streaming/direct.py','tests/streaming/controle_role4.py')) {
    Invoke-RoleDocker cp (Join-Path $root $rel) "hadoop-master:$remote/$rel"
}
Invoke-RoleDocker exec hadoop-master sed -i 's/\r$//' "$remote/scripts/jobs/submit-streaming.sh"
$name='tantan-role4-direct'
$existing=Invoke-RoleDocker ps -a --filter "name=^/$name$" --format '{{.Names}}'
if ($existing -eq $name) {
    $mount=Invoke-RoleDocker inspect --format '{{range .Mounts}}{{println .Source}}{{end}}' $name
    Write-Host "Existing dashboard mount: $mount"
    Invoke-RoleDocker start $name
} else {
    Invoke-RoleDocker run -d --name $name --network hadoop -p 127.0.0.1:8502:8501 -v "${dash}:/app:ro" tantan-dashboard streamlit run /app/pages/2_Direct.py --server.address=0.0.0.0 --server.port=8501
}
Write-Host 'http://localhost:8502 - check the session name against the Kafka topic printed below.'
Invoke-RoleDocker exec -e "TOPIC=$Topic" hadoop-master bash "$remote/scripts/jobs/submit-streaming.sh" $Mode
