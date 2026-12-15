# Decisions

| # | Topic | Decision | Why |
|---|---|---|---|
| 1 | Name in the message | "Welcome M. Umer to this MLOPS Class." | Assignment says to replace "Sikandar" with my name. |
| 2 | Model / dataset | The diagram shows a "model wrapped in Flask API", but the PDF names no dataset. I used the **Iris** dataset that ships with scikit-learn (no download or login) and a small RandomForest classifier exposed at `POST /predict`. | Public, no login, tiny, trains in about a second. |
| 3 | Where the model is trained | `train.py` runs in Jenkins (Train stage, for metrics) and again inside `docker build`, so the image always contains a model built from the same commit. The `.joblib` file is never committed. | No model binaries in Git. |
| 4 | Virtual environment | Named `.dk/`, as the assignment asks. Ignored by Git and Docker. | Assignment task list. |
| 5 | Jenkins | Runs in Docker (`p1-jenkins`, image `p1-jenkins:local` based on `jenkins/jenkins:lts`), with the Docker CLI inside and the host's Docker socket mounted, so the pipeline builds and runs images on Docker Desktop. Java is not installed on Windows, so Docker is the simplest way. | 8 GB RAM: heap limited to 384 MB, container limited to 1 GB. |
| 6 | Jenkins login | Setup wizard and security are disabled. UI bound only to `127.0.0.1:8095`. | Local demo only; nothing is reachable from outside the PC. |
| 7 | Job definition | Job `p1-flask-cicd` is "Pipeline script from SCM": Jenkins clones https://github.com/umer227/mlops-project-1 (branch `main`) and runs its `Jenkinsfile`. Created automatically by a Groovy init script. | Matches the diagram: Jenkins pulls from the Git repo. |
| 8 | Trigger on push | `pollSCM('* * * * *')`: Jenkins checks GitHub every minute and builds when a new commit appears. | A GitHub webhook needs a public URL; Jenkins listens only on 127.0.0.1 and no tunnel/account was allowed. Polling gives the same "push → build" behaviour. |
| 9 | "Deploys the image to the internet" | Jenkins pushes the image to a Docker registry and runs it. Registry = local `registry:2` container `p1-registry` on `127.0.0.1:5015`. A Docker Hub push stage is included but only runs when a Jenkins credential `dockerhub-creds` exists. | Docker Hub needs my login (not allowed to create accounts or use passwords). See "Left for me". |
| 10 | Serving | gunicorn (2 workers) inside the container, non-root user, `HEALTHCHECK` on `/health`. Container `p1-flask-app` published on `127.0.0.1:5011`. | Production-style server; port free and unique. |
| 11 | Ports | Jenkins 8095, app 5011, registry 5015 (all 127.0.0.1). | Avoid collisions with Projects 2–4 (5000, 8080, 8081, 8090). |
| 12 | Naming | Every Docker object starts with `p1-`. | Rule from the task; avoids collisions with other projects. |
| 13 | Line endings | `.gitattributes` with `* text=auto eol=lf`. | Global `core.autocrlf=true` printed CRLF warnings; LF is also right for the Linux Jenkins agent. The first local repo (never pushed) was re-initialised once to commit with LF. |
| 14 | Docker socket in Jenkins | `--group-add 0` instead of running Jenkins as root. | Socket is `root:root 660` on Docker Desktop. |
| 15 | Screenshots | Your tools from Project 3 copied to `docs/tools/` and adapted: default folder; `capture.ps1` now runs each command in a dot-sourced block (`. { cmd } \| Out-Host`) so `$x = ...` lines keep their value; web shots use `capture_cdp.py` (headless Edge, no address bar, same as Project 3). Commands kept short because the screen is 1366 px wide. | Real PowerShell windows / real pages. |
| 16 | Report | `docs/tools/build_report.py` + `docs/report_content.py` (Project 3 style, cover table from the Assignment 3 template, instructor M. Sikandar Hayat, date 15-12-2026). Two Stage View screenshots are cropped to the Stage View table (`*_table.png`, originals kept) so they are readable in the PDF. | Same format as Project 3. |
| 17 | Docs-only pushes | Pushing the report/README also triggers Jenkins (builds #3+) and redeploys the same app. | Expected behaviour of "every push builds"; harmless. |

## Created outside the project folder

Docker (Docker Desktop data, wherever your Docker disk image lives):

| Type | Name |
|---|---|
| Containers (running) | `p1-jenkins`, `p1-registry`, `p1-flask-app` |
| Volumes | `p1-jenkins-home` (Jenkins data), `p1-registry-data` (registry images) |
| Network | `p1-net` |
| Images built | `p1-jenkins:local` (1.1 GB), `p1-flask-app:local`, `p1-flask-app:<build>` / `:latest`, `localhost:5015/p1-flask-app:<build>` / `:latest` (the pipeline keeps the last 3 build tags) |
| Images pulled | `registry:2` (37 MB); `docker:29-cli` only as a build stage (build cache, no tagged image) |

Temporary (removed by the tools themselves): container `p1-flask-local` (manual test, removed),
containers `p1-smoke-<build>` (removed by every pipeline run), `%TEMP%\capture_*` and `edge-cdp-*` folders.
pip's download cache in `%LOCALAPPDATA%\pip\cache` grew by the packages installed into `.dk` (pip default, on C:).

GitHub: content of https://github.com/umer227/mlops-project-1 (branch `main`).

Nothing of other projects was modified, stopped or deleted (all their containers were already stopped when the session began).

## Left for me

| Item | Why | How |
|---|---|---|
| Push the image to Docker Hub ("deploy to the internet") | Needs your Docker Hub login/token; I may not create accounts or use passwords. | In Jenkins: Manage Jenkins → Credentials → add "Username with password", ID `dockerhub-creds` (user + access token); Manage Jenkins → System → Global properties → env var `DOCKERHUB_REPO=<user>/p1-flask-app`. The next push runs the stage. |
| Make the app reachable from the internet | Rule: UIs only on 127.0.0.1, no tunnel accounts. | Optional, only if your teacher wants it: e.g. a Cloudflare/ngrok tunnel to 127.0.0.1:5011. |
| Record the screen video | Only you can. | Follow `docs/DEMO_SCRIPT.md`. |
