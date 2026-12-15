<#
  Starts the CI/CD infrastructure of Project 1 in Docker (all names start with "p1-"):
    - network   p1-net        (Jenkins, smoke-test and app containers talk by name)
    - registry  p1-registry   (Docker registry, 127.0.0.1:5015) - where Jenkins pushes the image
    - jenkins   p1-jenkins    (127.0.0.1:8095, no login: local demo only)
  The Jenkins job "p1-flask-cicd" is created automatically from the GitHub repo (init.groovy.d).

  Usage: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start-jenkins.ps1 [-Rebuild]
#>
param([switch] $Rebuild)
$ErrorActionPreference = 'Continue'
$project = Split-Path $PSScriptRoot -Parent

function Test-Container($name) { [bool](docker ps -a --filter "name=^/$name$" --format '{{.Names}}') }

# 1. network
if (-not (docker network ls --filter name=^p1-net$ --format '{{.Name}}')) {
    docker network create p1-net | Out-Null
    Write-Host 'created network p1-net'
}

# 2. registry
if (Test-Container 'p1-registry') { docker start p1-registry | Out-Null }
else {
    docker run -d --name p1-registry --memory 128m -p 127.0.0.1:5015:5000 `
        -v p1-registry-data:/var/lib/registry registry:2 | Out-Null
}
Write-Host 'registry p1-registry : http://127.0.0.1:5015/v2/_catalog'

# 3. Jenkins image + container
if ($Rebuild -or -not (docker images -q p1-jenkins:local)) {
    docker build -t p1-jenkins:local (Join-Path $project 'jenkins')
    if ($LASTEXITCODE) { throw 'docker build failed' }
}
if ($Rebuild -and (Test-Container 'p1-jenkins')) { docker rm -f p1-jenkins | Out-Null }
if (Test-Container 'p1-jenkins') { docker start p1-jenkins | Out-Null }
else {
    # --group-add 0: the Docker socket is root:root 660, the jenkins user needs the root group to use it
    docker run -d --name p1-jenkins --network p1-net --memory 1g `
        -p 127.0.0.1:8095:8080 `
        -v p1-jenkins-home:/var/jenkins_home `
        -v /var/run/docker.sock:/var/run/docker.sock --group-add 0 `
        p1-jenkins:local | Out-Null
}

Write-Host 'Waiting for Jenkins ...'
for ($i = 0; $i -lt 60; $i++) {
    try {
        $r = Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8095/api/json -TimeoutSec 5
        if ($r.StatusCode -eq 200) { break }
    } catch { }
    Start-Sleep 5
}
docker ps --filter name=^/p1- --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
Write-Host 'Jenkins: http://127.0.0.1:8095/job/p1-flask-cicd/'
