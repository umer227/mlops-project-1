# Project 1 – Plan

Assignment: automate the deployment of a Python Flask web application with **Git, Jenkins and Docker**.
The page must show "Welcome M. Umer to this MLOPS Class." The diagram also asks for a model wrapped in a
Flask API, a Jenkins job, a trigger on every push, a Docker image build, deployment, and end-user access.

## Machine (checked 2026-12-15)

| Item | Value |
|---|---|
| OS | Windows 10 Pro 19045, Windows PowerShell 5.1 |
| CPU / RAM | 8 logical cores / 7.8 GB (about 1.9 GB free at start) |
| Disk | C: 7.6 GB free, D: 46 GB free |
| Tools | Python 3.14.7, Git 2.55, Docker Desktop 29.10 (WSL2), Edge, MS Word |
| Not installed | Java, gh, ngrok (not needed: Jenkins runs in Docker) |
| Docker | all other projects' containers already stopped; images `jenkins/jenkins:lts` and `python:3.12-slim` already local |

## Components (assignment task list)

| Task | File / folder |
|---|---|
| Flask application | `app.py` (welcome page, `/health`, `/predict` with the model) |
| Model ("model wrapped in Flask API" in the diagram) | `train.py` (Iris classifier, scikit-learn) |
| Dependencies | `requirements.txt` |
| Docker image | `Dockerfile` (trains the model at build time, runs gunicorn as non-root) |
| CI/CD pipeline | `Jenkinsfile` |
| Git ignore rules | `.gitignore` |
| Docker ignore rules | `.dockerignore` |
| Local virtual environment | `.dk/` |
| Tests | `tests/test_app.py` (pytest) |
| Jenkins server | `jenkins/Dockerfile`, `jenkins/plugins.txt`, `jenkins/init.groovy.d/`, `scripts/start-jenkins.ps1` |

## Steps (diagram numbering)

1. **Developers configure the Jenkins server defining jobs** – custom Jenkins image `p1-jenkins:local`
   (Docker CLI, Python, git plugin), container `p1-jenkins` on `127.0.0.1:8095`, job `p1-flask-cicd`
   created from the GitHub repo ("Pipeline script from SCM").
2. **(a)** Developers pull the code, build the model and wrap it in the Flask API: `.dk` venv, `train.py`,
   `python app.py`, pytest, local Docker build/run.
   **(b)** Developers commit and push changes to GitHub.
3. **Jenkins is triggered once a push is made** – `pollSCM('* * * * *')` (a GitHub webhook cannot reach
   127.0.0.1; see DECISIONS.md).
4. **Jenkins builds the Docker image** – stages Checkout → Install & Test → Train → Docker Build → Smoke Test.
5. **Jenkins deploys the image** – pushes it to a registry (`p1-registry`, 127.0.0.1:5015) and (re)starts the
   container `p1-flask-app` on `127.0.0.1:5011`. Docker Hub push is a conditional stage (needs the owner's login).
6. **End users access the application** – browser screenshots of the page, `/health`, `/predict`.
   Then a change is pushed and Jenkins redeploys automatically (proof of the full loop).

## Deliverables

Screenshots (`docs/screenshots`), report DOCX + PDF (`docs/report`), README, Postman collection,
`docs/DEMO_SCRIPT.md`, `docs/MORNING_SUMMARY.md`, `docs/DECISIONS.md`, push to
https://github.com/umer227/mlops-project-1
