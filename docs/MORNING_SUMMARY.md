# Morning summary – MLOps Project 1 (15-12-2026)

Everything in the assignment is built, run for real, screenshotted and pushed to GitHub.
Nothing is waiting for you except the optional items under "Left for you".

## What was done

1. Read the assignment PDF (Flask app + Git + Jenkins + Docker, message "Welcome M. Umer to this MLOPS
   Class.", the 7 required files and the 6-step diagram), your Assignment 3 template and Project 3 report.
   Checked the machine (8 cores, 7.8 GB RAM, 1366×768 screen, Python 3.14, Git 2.55, Docker 29.10, no Java)
   → `docs/PLAN.md`.
2. Built all assignment files: `app.py`, `requirements.txt`, `Dockerfile`, `Jenkinsfile`, `.gitignore`,
   `.dockerignore`, `.dk/` venv, plus `train.py` (Iris model wrapped in the Flask API, as in the diagram),
   tests, the Jenkins server definition (`jenkins/`) and `scripts/start-jenkins.ps1`.
3. Ran every step and took 32 screenshots (real PowerShell windows + headless-Edge page shots).
4. Two real pushes went through the whole pipeline automatically:
   * build **#1** (commit 9b87c83) – "Started by an SCM change", SUCCESS, deployed version 1;
   * build **#2** (commit ed3b316, a real code change) – detected by Poll SCM, SUCCESS, deployed version 2.
   The later documentation pushes also trigger builds (#3, …) that redeploy the same app – that is the
   expected "every push builds" behaviour.
5. Report DOCX + PDF in your Project 3 style, README, Postman collection, demo script, decisions.
6. Pushed to https://github.com/umer227/mlops-project-1 (credential scan clean: no tokens/keys/passwords,
   no `.dk`, model binaries, `.env` or Jenkins state in Git).

## Where everything is

| What | Where |
|---|---|
| Project | `D:\mlops project 1` |
| Report | `docs\report\MLOps_Project_1_Flask_CICD.pdf` and `.docx` (30 pages, 32 figures) |
| Report source / builder | `docs\report_content.py`, `docs\tools\build_report.py` (`.dk\Scripts\python.exe docs\tools\build_report.py`) |
| Screenshots | `docs\screenshots\` (`fig*` = PowerShell, `web*` = browser) |
| Screenshot scripts | `docs\tools\shots_0*.ps1`, `capture.ps1`, `capture_cdp.py`, `capture_web.ps1` |
| Plan / decisions | `docs\PLAN.md`, `docs\DECISIONS.md` |
| Demo video script | `docs\DEMO_SCRIPT.md` |
| Postman collection | `docs\p1-flask-app.postman_collection.json` |
| GitHub | https://github.com/umer227/mlops-project-1 |

## URLs, ports, logins (all on 127.0.0.1 only)

| Service | URL | Login |
|---|---|---|
| Flask app (deployed by Jenkins) | http://127.0.0.1:5011/ (`/health`, `POST /predict`) | none |
| Jenkins | http://127.0.0.1:8095/job/p1-flask-cicd/ | **none** – setup wizard and security disabled (local demo; port bound to 127.0.0.1) |
| Docker registry | http://127.0.0.1:5015/v2/_catalog | none |

## Verified

* `pytest`: 5/5 passed locally and in Jenkins (JUnit report in Jenkins).
* Model accuracy 0.9667 on the Iris test split.
* Manual Docker build/run: container healthy, page and API OK.
* Jenkins job created automatically; build #1 and build #2 started by SCM change and SUCCESS; smoke test,
  registry push (tags 1, 2, latest), deploy and "Verify Deployment" all passed.
* After the push of ed3b316 the live page changed to "version 2" with the model accuracy, with no manual step.
* Postman requests checked against the live app (200/200/200/200/400 as expected).
* Report PDF opened and checked page by page (no missing images).

## Created outside the project folder (all prefixed `p1-`)

| Type | Name | State now |
|---|---|---|
| Container | `p1-flask-app` | running (restart policy `unless-stopped`, 384 MB limit) |
| Container | `p1-jenkins` | running (1 GB limit; polls GitHub every minute) |
| Container | `p1-registry` | running (128 MB limit) |
| Volumes | `p1-jenkins-home`, `p1-registry-data` | in use |
| Network | `p1-net` | in use |
| Images | `p1-jenkins:local`, `p1-flask-app:*`, `localhost:5015/p1-flask-app:*`, `registry:2` | – |

Memory in use by these three containers: about 0.8 GB.

Stop them (frees the RAM):
```powershell
docker stop p1-flask-app p1-jenkins p1-registry
```
Start them again:
```powershell
cd "D:\mlops project 1"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start-jenkins.ps1
docker start p1-flask-app
```
Remove everything of this project later (only if you want to; does not touch other projects):
```powershell
docker rm -f p1-flask-app p1-jenkins p1-registry
docker volume rm p1-jenkins-home p1-registry-data
docker network rm p1-net
docker rmi p1-jenkins:local registry:2
docker images --format "{{.Repository}}:{{.Tag}}" | Select-String "p1-flask-app" | ForEach-Object { docker rmi $_.ToString() }
```

## Things of other projects

Nothing was stopped, changed or deleted. All containers of your other projects (`p2-*`, `p4-*`, `rc-*`,
`mlops-jenkins`, the minikube profiles) were **already stopped** when I started, so I did not need to stop
anything. No minikube cluster was used.

## Left for you

* **Docker Hub push** ("deploys the image to the internet"): needs your Docker Hub token. Steps are in
  `docs/DECISIONS.md` → "Left for me" and in the README (credential `dockerhub-creds` + `DOCKERHUB_REPO`).
  Until then the stage "Push to Docker Hub" shows as skipped.
* **Screen recording**: follow `docs/DEMO_SCRIPT.md`.
* Optional: making the app public on the internet (a tunnel) was not done because of your 127.0.0.1 rule.
