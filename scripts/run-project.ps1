<#
  Runs the whole Project 1 workflow in this terminal, step by step, so it can be watched:
  tools -> .dk venv -> train -> tests -> Docker build/run check -> Jenkins/registry -> deployed app.
  Usage: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\run-project.ps1
#>
$ErrorActionPreference = 'Continue'
$project = Split-Path $PSScriptRoot -Parent
Set-Location $project
function Step($t) { Write-Host ''; Write-Host ('=' * 70) -ForegroundColor Cyan; Write-Host $t -ForegroundColor Cyan; Write-Host ('=' * 70) -ForegroundColor Cyan }

Step 'Step 1: Tools'
python --version; git --version; docker --version

Step 'Step 2: .dk virtual environment'
if (-not (Test-Path .dk\Scripts\python.exe)) { python -m venv .dk }
& .\.dk\Scripts\python.exe -m pip install -q --disable-pip-version-check -r requirements.txt
& .\.dk\Scripts\python.exe -c "import sys; from importlib.metadata import version as v; print('venv:', sys.prefix); print('flask', v('flask'), '| scikit-learn', v('scikit-learn'))"

Step 'Step 3: Train the model (train.py)'
& .\.dk\Scripts\python.exe train.py

Step 'Step 4: Run the tests (pytest)'
& .\.dk\Scripts\python.exe -m pytest -v

Step 'Step 5: Build and run the Docker image manually'
docker build -q -t p1-flask-app:local .
docker rm -f p1-flask-local 2>$null | Out-Null
docker run -d --name p1-flask-local -p 127.0.0.1:5012:5000 p1-flask-app:local | Out-Null
for ($i = 0; $i -lt 30; $i++) { try { $h = Invoke-RestMethod http://127.0.0.1:5012/health -TimeoutSec 2; break } catch { Start-Sleep 1 } }
Write-Host 'Container p1-flask-local /health:'; $h | Format-Table
docker rm -f p1-flask-local | Out-Null
Write-Host 'Test container removed.'

Step 'Step 6: Jenkins server, registry and network'
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start-jenkins.ps1

Step 'Step 7: Jenkins builds (started by git push / Poll SCM, or Build Now)'
$b = Invoke-RestMethod 'http://127.0.0.1:8095/job/p1-flask-cicd/api/json?tree=builds[number,result]'
$b.builds | Format-Table number, result
Write-Host 'Jenkins: http://127.0.0.1:8095/job/p1-flask-cicd/'

Step 'Step 8: Image in the registry and deployed container'
Invoke-RestMethod http://127.0.0.1:5015/v2/p1-flask-app/tags/list | ConvertTo-Json -Compress
docker ps --filter name=^/p1- --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'

Step 'Step 9: End user access (http://127.0.0.1:5011)'
$page = Invoke-WebRequest http://127.0.0.1:5011/ -UseBasicParsing
$page.Content -split "`n" | Select-String '<h1>|accuracy|version'
Invoke-RestMethod http://127.0.0.1:5011/health | Format-Table
$body = '{"features": [6.7, 3.0, 5.2, 2.3]}'
Invoke-RestMethod http://127.0.0.1:5011/predict -Method Post -ContentType application/json -Body $body | ConvertTo-Json -Compress

Step 'Done. Open http://127.0.0.1:5011 in the browser.'
