# Screenshots: tools, project files, .dk venv, model, tests, local Flask run.
param([string[]] $Only)
$cap = Join-Path $PSScriptRoot 'capture.ps1'
function Shot($name, [string[]]$cmds, $rows = 30) {
    if ($Only -and ($Only -notcontains $name)) { return }
    & $cap -Name $name -Rows $rows -Cols 150 -Commands $cmds
}

Shot fig01_tool_versions @(
    'python --version', 'git --version', 'docker --version',
    'docker info --format "Docker Engine {{.ServerVersion}} on {{.OperatingSystem}}, CPUs: {{.NCPU}}"',
    '"RAM: {0:N1} GB" -f ((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)') 18

Shot fig02_project_files @(
    'Get-ChildItem -Force -Exclude .git,.dk,docs | Format-Table Mode, Name, Length -AutoSize',
    'Get-ChildItem jenkins, tests -Recurse -File | Resolve-Path -Relative') 34

Shot fig03_venv_create @(
    'python -m venv .dk',
    '.\.dk\Scripts\Activate.ps1',
    'python -c "import sys; print(sys.prefix)"',
    'pip install -r requirements.txt --disable-pip-version-check | Select-String "^Collecting"',
    'pip list | Select-String "^(Flask|gunicorn|scikit-learn|joblib|pytest) "') 22

Shot fig04_train_model @(
    '.\.dk\Scripts\Activate.ps1',
    'python train.py',
    'Get-ChildItem model | Select-Object Name, Length') 24

Shot fig05_pytest @(
    '.\.dk\Scripts\Activate.ps1',
    'python -m pytest -v') 24

Shot fig06_flask_local @(
    '.\.dk\Scripts\Activate.ps1',
    '$env:PORT = "5001"',
    '$flask = Start-Process python app.py -PassThru -WindowStyle Hidden; Start-Sleep 10',
    '$page = Invoke-WebRequest http://127.0.0.1:5001/ -UseBasicParsing',
    '$page.StatusCode; $page.Content -split "\n" | Select-String "<h1>"',
    'Invoke-RestMethod http://127.0.0.1:5001/health',
    '$body = ''{"features": [5.1, 3.5, 1.4, 0.2]}''',
    '$url = "http://127.0.0.1:5001/predict"',
    '$r = Invoke-RestMethod $url -Method Post -ContentType application/json -Body $body',
    '$r | ConvertTo-Json -Compress',
    'Stop-Process -Id $flask.Id') 30
