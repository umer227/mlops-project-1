# Screenshots: deployment checks and the "push -> automatic redeploy" loop.
param([string[]] $Only)
$cap = Join-Path $PSScriptRoot 'capture.ps1'
function Shot($name, [string[]]$cmds, $rows = 30) {
    if ($Only -and ($Only -notcontains $name)) { return }
    & $cap -Name $name -Rows $rows -Cols 150 -Commands $cmds
}

Shot fig22_deployment_check @(
    'docker ps --filter name=^/p1- --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"',
    'Invoke-RestMethod http://127.0.0.1:5015/v2/_catalog | ConvertTo-Json -Compress',
    'Invoke-RestMethod http://127.0.0.1:5015/v2/p1-flask-app/tags/list | ConvertTo-Json -Compress',
    'Invoke-RestMethod http://127.0.0.1:5011/health',
    '$body = ''{"features": [6.0, 2.7, 4.1, 1.3]}''',
    'Invoke-RestMethod http://127.0.0.1:5011/predict -Method Post -ContentType application/json -Body $body') 34

Shot fig24_git_push_change @(
    'git diff --stat',
    'git add app.py Jenkinsfile tests/test_app.py',
    'git commit -q -m "Show model accuracy on the home page; raise app memory limit to 384m"',
    '$env:GCM_INTERACTIVE = "never"; git push origin main 2>&1 | ForEach-Object { "$_" }',
    'git log --oneline -3') 26

Shot fig29_after_redeploy @(
    '$b = Invoke-RestMethod "http://127.0.0.1:8095/job/p1-flask-cicd/api/json?tree=builds[number,result]"',
    '$b.builds | Format-Table number, result',
    'docker ps --filter name=^/p1-flask-app --format "{{.Names}} | {{.Image}} | {{.Status}}"',
    'Invoke-RestMethod http://127.0.0.1:5011/health',
    '$page = Invoke-WebRequest http://127.0.0.1:5011/ -UseBasicParsing',
    '$page.Content -split "\n" | Select-String "<h1>|accuracy"',
    'Invoke-RestMethod http://127.0.0.1:5015/v2/p1-flask-app/tags/list | ConvertTo-Json -Compress') 32
