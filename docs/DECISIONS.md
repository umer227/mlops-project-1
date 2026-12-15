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

## Created outside the project folder

(updated as work goes on)

## Left for me

(updated as work goes on)
