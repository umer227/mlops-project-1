# Screen recording script (about 8–10 minutes)

Run every command in **Windows PowerShell** from the project folder:

```powershell
cd "D:\mlops project 1"
```

---

## Before you press record (about 5 minutes, not recorded)

1. Close heavy programs (8 GB RAM).
2. Start the CI/CD containers (if they are stopped) and wait until Jenkins answers:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start-jenkins.ps1
   ```
   ```powershell
   docker start p1-flask-app
   ```
3. Open these browser tabs:
   - https://github.com/umer227/mlops-project-1
   - http://127.0.0.1:8095/job/p1-flask-cicd/ (Jenkins)
   - http://127.0.0.1:5011/ (the app)
4. Make the PowerShell font large (right-click title bar → Properties → Font, size 20+).
5. Prepare a small visible change to push during the video, for example in `app.py` change
   `Python Flask web application deployed automatically` to `Flask web application deployed automatically (live demo)`.
   Do **not** save it yet.

**Recording tool:** OBS Studio or the Windows Snipping Tool screen recorder (records the whole screen,
so switching between PowerShell and the browser is captured).

---

## Scene 1: Introduction and repository (1 min)

Show the GitHub tab, scroll through the README.

> "This is my MLOps Project 1. It automates the deployment of a Python Flask web application with Git,
> Jenkins and Docker. The app shows 'Welcome M. Umer to this MLOPS Class.' and also serves an Iris model
> through a Flask API. All files from the assignment are here: app.py, requirements.txt, Dockerfile,
> Jenkinsfile, .gitignore and .dockerignore. The .dk virtual environment is on my laptop only."

## Scene 2: Local development with the .dk environment (1.5 min)

```powershell
.\.dk\Scripts\Activate.ps1
```
```powershell
python train.py
```
```powershell
python -m pytest -v
```

> "First I work locally in the .dk virtual environment. train.py trains the Iris classifier – 96.7 percent
> accuracy – and pytest runs five tests: the welcome message, the health endpoint, a prediction, wrong
> input and the model accuracy."

## Scene 3: Dockerfile and Jenkinsfile (1.5 min)

Open `Dockerfile` and `Jenkinsfile` in an editor (or `Get-Content Dockerfile`).

> "The Dockerfile uses python:3.12-slim, installs the requirements, trains the model during the build, runs
> as a non-root user with a health check, and starts gunicorn. The Jenkinsfile is the pipeline: Poll SCM
> checks GitHub every minute; then install and test, train, Docker build, a smoke test of the new image,
> push to the registry, an optional Docker Hub push, deploy, and verify."

## Scene 4: Jenkins server and job (1 min)

```powershell
docker ps --filter name=^/p1- --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
```

Switch to the Jenkins tab, open **Configure** and scroll to *Triggers* and *Pipeline*.

> "Jenkins runs in Docker with the Docker CLI inside. The job p1-flask-cicd is 'Pipeline script from SCM'
> pointing to my GitHub repository, with Poll SCM every minute. The stage view shows the previous builds."

## Scene 5: Push a change – Jenkins deploys automatically (3 min)

Save the prepared change in `app.py`, then:

```powershell
git add app.py
```
```powershell
git commit -m "Live demo change"
```
```powershell
git push
```

> "Now I push a change. I don't click anything in Jenkins."

Switch to Jenkins: within one minute a new build appears ("Started by an SCM change"). Open it,
show the **Polling Log**, then the **Console Output** while it runs, then the **Stage View** (all green,
about 1.5 minutes).

> "Jenkins found the new commit, ran the tests, trained the model, built the image, smoke-tested it,
> pushed it to the registry and replaced the running container."

## Scene 6: End users access the new version (1 min)

Refresh http://127.0.0.1:5011/ – the version badge shows the new build number and the changed text.

```powershell
Invoke-RestMethod http://127.0.0.1:5011/health
```
```powershell
$body = '{"features": [6.7, 3.0, 5.2, 2.3]}'
```
```powershell
Invoke-RestMethod http://127.0.0.1:5011/predict -Method Post -ContentType application/json -Body $body
```
```powershell
Invoke-RestMethod http://127.0.0.1:5015/v2/p1-flask-app/tags/list
```

> "The end user sees the new version. The API predicts 'virginica', and the registry keeps every build's
> image, so an older version could be deployed again. That is the complete workflow: Git → Jenkins →
> Docker → deployment → end users."

## After recording (optional)

Revert the demo change if you don't want to keep it:

```powershell
git revert --no-edit HEAD
```
```powershell
git push
```

Stop the containers to free memory:

```powershell
docker stop p1-flask-app p1-jenkins p1-registry
```
