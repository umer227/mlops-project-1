# Screenshots: local Docker build/run, Git init/commit/push.
param([string[]] $Only)
$cap = Join-Path $PSScriptRoot 'capture.ps1'
function Shot($name, [string[]]$cmds, $rows = 30) {
    if ($Only -and ($Only -notcontains $name)) { return }
    & $cap -Name $name -Rows $rows -Cols 150 -Commands $cmds
}

Shot fig07_docker_build @(
    'docker ps -a --filter name=^/p1- --format "{{.Names}}"',
    'cmd /c "docker build --progress=plain -t p1-flask-app:local . 2>&1" | Select-Object -Last 24',
    'docker images p1-flask-app') 38

Shot fig08_docker_run @(
    'docker run -d --name p1-flask-local -p 127.0.0.1:5012:5000 p1-flask-app:local',
    'Start-Sleep 8; docker ps --filter name=p1-flask-local --format "{{.Names}} | {{.Status}} | {{.Ports}}"',
    '$page = Invoke-WebRequest http://127.0.0.1:5012/ -UseBasicParsing',
    '$page.Content -split "\n" | Select-String "<h1>"',
    'Invoke-RestMethod http://127.0.0.1:5012/health',
    'docker logs p1-flask-local') 32

Shot fig10_git_init_commit @(
    'git init -b main',
    'git add .',
    'git status --short | Select-String -NotMatch "docs/"',
    '"plus " + (git status --short docs).Count + " files in docs/ (plan, decisions, tools, screenshots)"',
    'git commit -q -m "Project 1: Flask app, Iris model, Dockerfile, Jenkinsfile, Jenkins setup"',
    'git log --oneline') 36

Shot fig11_git_push @(
    '$env:GCM_INTERACTIVE = "never"; $env:GIT_TERMINAL_PROMPT = "0"',
    'git remote add origin https://github.com/umer227/mlops-project-1.git',
    'git remote -v',
    'git push -u origin main 2>&1 | ForEach-Object { "$_" }',
    'git status -sb') 24
