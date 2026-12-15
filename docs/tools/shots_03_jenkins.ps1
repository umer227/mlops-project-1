# Screenshots: Jenkins server, registry, pipeline runs, deployment.
param([string[]] $Only)
$cap = Join-Path $PSScriptRoot 'capture.ps1'
function Shot($name, [string[]]$cmds, $rows = 30) {
    if ($Only -and ($Only -notcontains $name)) { return }
    & $cap -Name $name -Rows $rows -Cols 150 -Commands $cmds
}

Shot fig12_jenkins_image @(
    'Get-Content jenkins\plugins.txt',
    'cmd /c "docker build -t p1-jenkins:local jenkins 2>&1" | Select-Object -Last 12',
    'docker images p1-jenkins') 30

Shot fig13_start_jenkins @(
    'docker ps -a --filter name=^/p1- --format "{{.Names}}"; docker volume ls --filter name=p1- -q',
    'powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start-jenkins.ps1',
    'docker network inspect p1-net --format "{{range .Containers}}{{.Name}} {{end}}"') 30
