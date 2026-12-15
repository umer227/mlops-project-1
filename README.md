# MLOps Project 1 – Flask app deployed with Git, Jenkins and Docker

**M. Umer (SAP ID 70154603) – MLOps, The University of Lahore**

A Python Flask web application that shows **"Welcome M. Umer to this MLOPS Class."** and serves an
Iris classifier ("model wrapped in Flask API"). Every push to `main` is detected by Jenkins, which
tests the code, trains the model, builds a Docker image, smoke-tests it, pushes it to a Docker
registry and deploys it as the container `p1-flask-app` on http://127.0.0.1:5011.

```
Developer ──git push──▶ GitHub ──Poll SCM (1 min)──▶ Jenkins (p1-jenkins)
                                                      │ Install & Test (pytest) → Train Model
                                                      │ Docker Build → Smoke Test Image
                                                      │ Push to Registry (p1-registry) → [Push to Docker Hub]
                                                      ▼ Deploy → Verify Deployment
                                             p1-flask-app (127.0.0.1:5011) ──▶ End users
```

Report: [`docs/report/MLOps_Project_1_Flask_CICD.pdf`](docs/report/MLOps_Project_1_Flask_CICD.pdf)
(also `.docx`), screenshots in [`docs/screenshots`](docs/screenshots).

## Files

| File / folder | Purpose |
|---|---|
| `app.py` | Flask app: `/` welcome page, `/health`, `POST /predict` (Iris model) |
| `train.py` | trains the Iris RandomForest model → `model/model.joblib`, `model/metrics.json` |
| `requirements.txt` | pinned Python dependencies |
| `Dockerfile` | python:3.12-slim image, trains the model at build time, gunicorn, non-root, HEALTHCHECK |
| `Jenkinsfile` | declarative CI/CD pipeline (Poll SCM trigger) |
| `.gitignore` / `.dockerignore` / `.gitattributes` | what Git / Docker ignore; LF line endings |
| `.dk/` | local Python virtual environment (not committed) |
| `tests/test_app.py` | pytest tests (welcome message, health, predictions, bad input, accuracy) |
| `jenkins/` | Jenkins image (Docker CLI + Python + plugins) and the job definition (`init.groovy.d`) |
| `scripts/start-jenkins.ps1` | starts network `p1-net`, registry `p1-registry`, Jenkins `p1-jenkins` |
| `docs/` | report, screenshots, plan, decisions, demo script, Postman collection, screenshot/report tools |

## Steps

Run everything in Windows PowerShell from the project folder (`cd "D:\mlops project 1"`).

To run the whole workflow in one go (tools, venv, train, tests, Docker check, Jenkins, deployed app):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\run-project.ps1
```

### 1. Local development (`.dk` virtual environment)

```powershell
python -m venv .dk
.\.dk\Scripts\Activate.ps1
pip install -r requirements.txt
python train.py                 # accuracy 0.9667
python -m pytest -v             # 5 passed
$env:PORT = "5001"; python app.py   # http://127.0.0.1:5001
```

### 2. Docker (manual check)

```powershell
docker build -t p1-flask-app:local .
docker run -d --name p1-flask-local -p 127.0.0.1:5012:5000 p1-flask-app:local
Invoke-RestMethod http://127.0.0.1:5012/health
docker rm -f p1-flask-local
```

### 3. Git

```powershell
git init -b main
git add .
git commit -m "Project 1: Flask app, Iris model, Dockerfile, Jenkinsfile, Jenkins setup"
git remote add origin https://github.com/umer227/mlops-project-1.git
git push -u origin main
```

### 4. Jenkins (diagram step 1)

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start-jenkins.ps1
```

* Jenkins: http://127.0.0.1:8095/job/p1-flask-cicd/ (no login – local demo, bound to 127.0.0.1 only)
* The job `p1-flask-cicd` ("Pipeline script from SCM", this repository, branch `main`) is created
  automatically and polls GitHub every minute.

### 5. Push → automatic deployment (diagram steps 2b–6)

```powershell
git commit -am "my change"
git push
```

Within about a minute Jenkins starts a build ("Started by an SCM change"). After about 1.5 minutes
the new version is live:

```powershell
Invoke-RestMethod http://127.0.0.1:5011/health          # version = Jenkins build number
Invoke-RestMethod http://127.0.0.1:5015/v2/p1-flask-app/tags/list
```

### API

```powershell
$body = '{"features": [5.1, 3.5, 1.4, 0.2]}'
Invoke-RestMethod http://127.0.0.1:5011/predict -Method Post -ContentType application/json -Body $body
```

A Postman collection is in [`docs/p1-flask-app.postman_collection.json`](docs/p1-flask-app.postman_collection.json).

### Optional: push to Docker Hub

In Jenkins add a "Username with password" credential with ID `dockerhub-creds` (Docker Hub user +
access token) and set a global environment variable `DOCKERHUB_REPO` (e.g. `umer227/p1-flask-app`).
The stage "Push to Docker Hub" then runs; otherwise it is skipped.

## Ports and names

| Component | Name | Address |
|---|---|---|
| Flask app (deployed by Jenkins) | container `p1-flask-app` | http://127.0.0.1:5011 |
| Jenkins | container `p1-jenkins`, volume `p1-jenkins-home` | http://127.0.0.1:8095 |
| Docker registry | container `p1-registry`, volume `p1-registry-data` | http://127.0.0.1:5015/v2/_catalog |
| Network | `p1-net` | – |

## Stop / start

```powershell
docker stop p1-flask-app p1-jenkins p1-registry
docker start p1-registry p1-jenkins p1-flask-app
```
