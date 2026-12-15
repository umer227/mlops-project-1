"""Content of the assignment report. docs/tools/build_report.py turns this into DOCX + PDF.

Each section = Heading 1. Each step = Heading 2 with optional file listing, commands,
screenshots (files in docs/screenshots) and an explanation.
"""

COVER = {
    "title": "MLOps Project 1: Flask App CI/CD with Git, Jenkins and Docker",
    "rows": [
        ("University", "The University of Lahore"),
        ("Subject", "MLOps (CS02125)"),
        ("Instructor", "M. Sikandar Hayat"),
        ("Student Name", "M. Umer"),
        ("SAP ID", "70154603"),
        ("GitHub Repository", "https://github.com/umer227/mlops-project-1"),
        ("Submission Date", "15-12-2026"),
    ],
}

INTRO = (
    "This project automates the deployment of a simple Python Flask web application with Git, Jenkins "
    "and Docker. The application displays the message \"Welcome M. Umer to this MLOPS Class.\" and, as "
    "shown in the assignment diagram, also serves a machine-learning model wrapped in a Flask API "
    "(an Iris flower classifier trained with scikit-learn). Every push to the GitHub repository is "
    "detected by Jenkins, which tests the code, trains the model, builds a Docker image, pushes it to a "
    "Docker registry and deploys it as a container that end users open in the browser. "
    "Environment: Windows 10 Pro, Windows PowerShell 5.1, Docker Desktop (WSL2 backend), 8 CPU cores / "
    "8 GB RAM. All commands were run in Windows PowerShell; command figures are screenshots of the real "
    "PowerShell windows, and the Flask, Jenkins and GitHub figures are screenshots of their web pages."
)

WORKFLOW = ("Developer  →  Git (GitHub)  →  Jenkins (Poll SCM)  →  Test & Train  →  "
            "Docker Image  →  Registry  →  Deploy (container)  →  End Users")

SECTIONS = [
    {
        "title": "Part 1: Environment and Project Setup",
        "steps": [
            {
                "title": "Step 1.1: Verify the tools",
                "commands": ["python --version", "git --version", "docker --version",
                             'docker info --format "Docker Engine {{.ServerVersion}} on {{.OperatingSystem}}, CPUs: {{.NCPU}}"'],
                "figures": [("fig01_tool_versions.png", "Python, Git and Docker installed on the Windows machine")],
                "explanation": (
                    "Python 3.14.7 is used for local development, Git 2.55 for version control and Docker 29.10.1 "
                    "(Docker Desktop with the WSL2 backend) for building and running containers. Java is not "
                    "installed on this computer, so Jenkins itself is also run inside Docker (Part 3). The machine "
                    "has 7.8 GB RAM, so every container gets a small memory limit."
                ),
            },
            {
                "title": "Step 1.2: Project structure",
                "commands": ['cd "D:\\mlops project 1"',
                             "Get-ChildItem -Force -Exclude .git,.dk,docs | Format-Table Mode, Name, Length -AutoSize",
                             "Get-ChildItem jenkins, tests -Recurse -File | Resolve-Path -Relative"],
                "figures": [("fig02_project_files.png", "Files required by the assignment")],
                "explanation": (
                    "The project contains every file from the assignment task list: app.py (Flask application), "
                    "requirements.txt (dependencies), Dockerfile (image instructions), Jenkinsfile (CI/CD "
                    "pipeline), .gitignore and .dockerignore, and the .dk/ virtual environment (created in "
                    "Step 2.4). In addition, train.py trains the model that the diagram shows inside the Flask "
                    "API, tests/test_app.py holds the automated tests, and the jenkins/ folder defines the "
                    "Jenkins server (image, plugins and the job definition)."
                ),
            },
        ],
    },
    {
        "title": "Part 2: Project Files and Local Development (Diagram Step 2a)",
        "steps": [
            {
                "title": "Step 2.1: app.py – the Flask application",
                "code_file": "app.py",
                "explanation": (
                    "The home page '/' shows the required message \"Welcome M. Umer to this MLOPS Class.\" "
                    "together with the build version, the model status and the model accuracy. '/health' returns "
                    "a small JSON status that Docker's HEALTHCHECK and the Jenkins smoke test use. '/predict' is "
                    "the model wrapped in the Flask API: it receives the four Iris measurements as JSON, checks "
                    "the input (bad input returns HTTP 400) and returns the predicted species and the class "
                    "probabilities. The model is loaded once (lazily) from model/model.joblib. APP_VERSION is set "
                    "by Jenkins to the build number, so the page shows which build is running."
                ),
            },
            {
                "title": "Step 2.2: train.py – build the model",
                "code_file": "train.py",
                "explanation": (
                    "The assignment PDF does not name a dataset, so the Iris dataset that ships with scikit-learn "
                    "was used (public, no download or login needed). The data is split 80/20 (stratified), a "
                    "RandomForest classifier is trained and evaluated, and the model with its class and feature "
                    "names is saved to model/model.joblib. The accuracy is written to model/metrics.json, which "
                    "Jenkins archives as a build artifact. The model file is not committed to Git; it is rebuilt "
                    "by Jenkins and inside the Docker image."
                ),
            },
            {
                "title": "Step 2.3: requirements.txt – Python dependencies",
                "code_file": "requirements.txt",
                "explanation": (
                    "All dependencies are pinned to exact versions so that the developer's machine, the Jenkins "
                    "agent and the Docker image install the same packages: Flask (web framework), gunicorn "
                    "(production WSGI server used in the container), scikit-learn and joblib (model) and pytest "
                    "(tests)."
                ),
            },
            {
                "title": "Step 2.4: .dk/ – Python virtual environment for local development",
                "commands": ["python -m venv .dk", ".\\.dk\\Scripts\\Activate.ps1",
                             'python -c "import sys; print(sys.prefix)"',
                             "pip install -r requirements.txt",
                             'pip list | Select-String "^(Flask|gunicorn|scikit-learn|joblib|pytest) "'],
                "figures": [("fig03_venv_create.png", "Virtual environment .dk created and dependencies installed")],
                "explanation": (
                    "'python -m venv .dk' creates the virtual environment named .dk, as required by the assignment. "
                    "Activating it makes 'python' and 'pip' point to .dk (sys.prefix shows D:\\mlops project 1\\.dk), "
                    "so packages are installed only for this project and not into the global Python. "
                    "'pip install -r requirements.txt' installs the five pinned packages and their dependencies "
                    "(numpy, scipy, werkzeug, ...). The .dk folder is listed in .gitignore and .dockerignore, so it "
                    "never goes into Git or into the Docker image."
                ),
            },
            {
                "title": "Step 2.5: Train the model",
                "commands": ["python train.py", "Get-ChildItem model | Select-Object Name, Length"],
                "figures": [("fig04_train_model.png", "Iris model trained: accuracy 0.9667 on the test set")],
                "explanation": (
                    "Training uses 120 rows and tests on 30 rows. The model reaches an accuracy of 0.9667 "
                    "(29 of 30 test flowers classified correctly). The model (about 195 KB) and the metrics file "
                    "are stored in the model/ folder."
                ),
            },
            {
                "title": "Step 2.6: Run the automated tests",
                "commands": ["python -m pytest -v"],
                "figures": [("fig05_pytest.png", "All 5 tests passed")],
                "explanation": (
                    "tests/test_app.py uses Flask's test client, so no server has to be started. It checks that "
                    "the home page contains the welcome message, that /health reports the model as loaded, that "
                    "a typical setosa flower is predicted correctly, that wrong input is rejected with HTTP 400 "
                    "and that the model accuracy is at least 0.9. The same tests run in Jenkins on every push."
                ),
            },
            {
                "title": "Step 2.7: Run the Flask application locally",
                "commands": ['$env:PORT = "5001"',
                             "$flask = Start-Process python app.py -PassThru -WindowStyle Hidden; Start-Sleep 10",
                             "$page = Invoke-WebRequest http://127.0.0.1:5001/ -UseBasicParsing",
                             '$page.StatusCode; $page.Content -split "\\n" | Select-String "<h1>"',
                             "Invoke-RestMethod http://127.0.0.1:5001/health",
                             "$body = '{\"features\": [5.1, 3.5, 1.4, 0.2]}'",
                             '$url = "http://127.0.0.1:5001/predict"',
                             "$r = Invoke-RestMethod $url -Method Post -ContentType application/json -Body $body",
                             "$r | ConvertTo-Json -Compress",
                             "Stop-Process -Id $flask.Id"],
                "figures": [("fig06_flask_local.png", "Flask development server: welcome page, health and prediction")],
                "explanation": (
                    "The app is started with Flask's development server on 127.0.0.1:5001, then called from "
                    "PowerShell: the page returns HTTP 200 with the welcome heading, /health shows that the model "
                    "is loaded and /predict classifies the flower as setosa with probability 1.0. "
                    "Problem faced: the first attempt printed 'Unable to connect to the remote server'. The cause "
                    "was in the screenshot script, which added '| Out-Host' to every command line; for a line like "
                    "'$env:PORT = \"5001\"' this assigned the (empty) pipeline result, so PORT was empty and Flask "
                    "started on its default port 5000. The script was changed to run each command inside a "
                    "dot-sourced block, and the wait was raised from 4 to 10 seconds because the first import of "
                    "scikit-learn in a fresh environment is slow."
                ),
            },
            {
                "title": "Step 2.8: Dockerfile – containerise the application",
                "code_file": "Dockerfile",
                "explanation": (
                    "The image starts from python:3.12-slim. requirements.txt is copied and installed before the "
                    "code, so this slow layer is reused from the cache when only the code changes. train.py runs "
                    "during the build, so every image contains a model trained from the same commit. APP_VERSION "
                    "is passed as a build argument (Jenkins uses the build number). The app runs as a non-root "
                    "user, a HEALTHCHECK calls /health every 30 seconds, and gunicorn with 2 workers serves the app "
                    "on port 5000 instead of the Flask development server."
                ),
            },
            {
                "title": "Step 2.9: Build the Docker image manually",
                "commands": ['docker ps -a --filter name=^/p1- --format "{{.Names}}"',
                             'cmd /c "docker build --progress=plain -t p1-flask-app:local . 2>&1" | Select-Object -Last 24',
                             "docker images p1-flask-app"],
                "figures": [("fig07_docker_build.png", "Image p1-flask-app:local built; the model is trained during the build")],
                "explanation": (
                    "Before creating anything, 'docker ps -a' confirms that no container with the project prefix "
                    "'p1-' exists (other projects on this computer use other prefixes, so names cannot collide). "
                    "The build output shows the model being trained inside the image (accuracy 0.9667), the "
                    "non-root user being created and the image being named p1-flask-app:local (131 MB compressed "
                    "content). BuildKit writes its progress to stderr, so 'cmd /c ... 2>&1' is used to show the "
                    "last lines in PowerShell."
                ),
            },
            {
                "title": "Step 2.10: Run the container manually",
                "commands": ["docker run -d --name p1-flask-local -p 127.0.0.1:5012:5000 p1-flask-app:local",
                             'docker ps --filter name=p1-flask-local --format "{{.Names}} | {{.Status}} | {{.Ports}}"',
                             "Invoke-RestMethod http://127.0.0.1:5012/health",
                             "docker logs p1-flask-local",
                             "docker rm -f p1-flask-local"],
                "figures": [("fig08_docker_run.png", "Container running and healthy, gunicorn started with 2 workers"),
                            ("fig09_web_local_container.png", "Browser: http://127.0.0.1:5012 served by the container")],
                "explanation": (
                    "The container is published only on 127.0.0.1 (port 5012), so it is reachable from this "
                    "computer only. After a few seconds Docker reports it as '(healthy)' because the HEALTHCHECK "
                    "succeeded. The logs show gunicorn listening on 0.0.0.0:5000 inside the container with two "
                    "worker processes. The browser shows the welcome message, 'version dev' (no build number for a "
                    "manual build) and 'model: loaded'; the container ID appears as the host name. The test "
                    "container was removed afterwards; from now on Jenkins builds and deploys the app."
                ),
            },
            {
                "title": "Step 2.11: .gitignore – files Git should ignore",
                "code_file": ".gitignore",
                "explanation": (
                    "Git must not store the virtual environment (.dk/), Python caches, the trained model binaries "
                    "(model/, *.joblib), any secrets (.env, keys, kubeconfig, credential files), Jenkins state, "
                    "large data or logs. A .gitattributes file ('* text=auto eol=lf') was also added: on the first "
                    "commit Git printed 'LF will be replaced by CRLF' warnings because the global setting "
                    "core.autocrlf is true on this computer. With LF line endings in the repository the Jenkinsfile "
                    "and scripts also run correctly on the Linux Jenkins agent. Since nothing had been pushed yet, "
                    "the new local repository was simply initialised again."
                ),
            },
            {
                "title": "Step 2.12: .dockerignore – files Docker should ignore",
                "code_file": ".dockerignore",
                "explanation": (
                    "The build context only needs requirements.txt, app.py and train.py. Excluding the virtual "
                    "environment, Git history, tests, docs, Jenkins files and local model files keeps the context "
                    "small (faster builds), prevents the Windows .dk environment from being copied into a Linux "
                    "image and makes sure secrets such as .env can never end up inside an image."
                ),
            },
            {
                "title": "Step 2.13: Jenkinsfile – the CI/CD pipeline",
                "code_file": "Jenkinsfile",
                "explanation": (
                    "The declarative pipeline is stored in the repository, so the pipeline itself is "
                    "version-controlled. 'triggers { pollSCM(...) }' makes Jenkins check GitHub every minute. "
                    "Stages: Checkout (shows the commit), Install & Test (creates the .dk venv in the workspace, "
                    "installs requirements, runs pytest and publishes the JUnit results), Train Model (archives "
                    "metrics.json), Docker Build (image tagged with the build number and 'latest'), Smoke Test "
                    "Image (starts a temporary container on the p1-net network and checks /health, the welcome "
                    "message and /predict), Push to Registry, Push to Docker Hub (only when a Docker Hub repository "
                    "and the credential 'dockerhub-creds' are configured, otherwise skipped), Deploy (replaces the "
                    "running container p1-flask-app, port 127.0.0.1:5011) and Verify Deployment (waits until "
                    "/health reports the new build number). The post section keeps only the last three image tags. "
                    "The deploy happens only after the tests and the smoke test have passed, so a broken commit "
                    "never replaces the running application."
                ),
            },
        ],
    },
    {
        "title": "Part 3: Automated Deployment Workflow (Diagram Steps 1 – 6)",
        "steps": [
            {
                "title": "Step 1: Developers configure the Jenkins server defining jobs",
                "code_file": "jenkins/Dockerfile",
                "explanation": (
                    "Jenkins runs in Docker from a custom image based on jenkins/jenkins:lts. The image adds "
                    "Python 3 (to run the tests and train the model) and the Docker CLI (copied from the official "
                    "docker:29-cli image) so that pipeline stages can build and run images on Docker Desktop. The "
                    "setup wizard is disabled and the Java heap is limited to 384 MB because the laptop has only "
                    "8 GB RAM. jenkins-plugin-cli installs the plugins listed in jenkins/plugins.txt: "
                    "workflow-aggregator (Pipeline), git, junit, credentials-binding, pipeline-stage-view and "
                    "pipeline-graph-view."
                ),
            },
            {
                "title": "Step 1 (cont.): The job definition (init script)",
                "code_file": "jenkins/init.groovy.d/01-create-job.groovy",
                "explanation": (
                    "This Groovy script runs every time Jenkins starts and defines the job 'p1-flask-cicd' as code: "
                    "a Pipeline job of type 'Pipeline script from SCM' that clones "
                    "https://github.com/umer227/mlops-project-1.git, branch main, and runs its Jenkinsfile. It also "
                    "adds the Poll SCM trigger (every minute) and sets the Jenkins URL. Because the job is defined "
                    "in a file, the Jenkins server can be recreated at any time without clicking through the UI."
                ),
            },
            {
                "title": "Step 1 (cont.): Build the Jenkins image and start the CI/CD infrastructure",
                "commands": ["docker build -t p1-jenkins:local jenkins",
                             "powershell -NoProfile -ExecutionPolicy Bypass -File scripts\\start-jenkins.ps1",
                             'docker network inspect p1-net --format "{{range .Containers}}{{.Name}} {{end}}"'],
                "figures": [("fig12_jenkins_image.png", "Jenkins image p1-jenkins:local with the plugins from plugins.txt"),
                            ("fig13_start_jenkins.png", "Network p1-net, registry p1-registry and Jenkins p1-jenkins started")],
                "explanation": (
                    "The first build of the Jenkins image took a few minutes (downloading the base image, apt "
                    "packages and plugins); the rebuild shown in the screenshot uses the cache. scripts/start-jenkins.ps1 "
                    "creates the Docker network p1-net, starts a Docker registry (p1-registry, 127.0.0.1:5015, "
                    "image registry:2 was pulled) and starts Jenkins (p1-jenkins, 127.0.0.1:8095, 1 GB memory limit, "
                    "data in the volume p1-jenkins-home). The host's Docker socket is mounted into Jenkins. "
                    "Problem faced: inside the container the jenkins user got 'permission denied while trying to "
                    "connect to the docker API', because the socket belongs to root:root with mode 660. Starting the "
                    "container with '--group-add 0' gives the jenkins user the socket's group, which solved it "
                    "without running Jenkins as root. All ports are bound to 127.0.0.1 only."
                ),
            },
            {
                "title": "Step 1 (cont.): Jenkins UI and job configuration",
                "figures": [("web14_jenkins_dashboard.png", "Jenkins dashboard (http://127.0.0.1:8095) with the job p1-flask-cicd"),
                            ("web15_job_triggers.png", "Job trigger: Poll SCM every minute"),
                            ("web16_job_scm.png", "Pipeline script from SCM: GitHub repository, Jenkinsfile")],
                "explanation": (
                    "The dashboard lists the job created by the init script (the figure was taken after the second "
                    "build). The configuration page shows the 'Poll SCM' trigger with the schedule '* * * * *' and "
                    "the pipeline definition 'Pipeline script from SCM' with Git and the GitHub repository URL. No "
                    "credentials are needed because the repository is public. Jenkins warns that polling every "
                    "minute is frequent; for this demo a short interval makes the deployment start quickly after a "
                    "push. A GitHub webhook would be the alternative, but GitHub cannot reach a Jenkins that "
                    "listens only on 127.0.0.1 of a laptop, so polling was chosen."
                ),
            },
            {
                "title": "Step 2 (a): Developers pull the code and build the model wrapped in the Flask API",
                "explanation": (
                    "This step is Part 2 of this report: the developer works in the .dk virtual environment, "
                    "trains the Iris model (train.py), wraps it in the Flask API (app.py, /predict), runs the tests "
                    "and checks the Docker image locally before committing."
                ),
            },
            {
                "title": "Step 2 (b): Developers commit the code and push it to the Git repository",
                "commands": ["git init -b main", "git add .", "git status --short",
                             'git commit -m "Project 1: Flask app, Iris model, Dockerfile, Jenkinsfile, Jenkins setup"',
                             "git remote add origin https://github.com/umer227/mlops-project-1.git",
                             "git push -u origin main"],
                "figures": [("fig10_git_init_commit.png", "Local Git repository and first commit"),
                            ("fig11_git_push.png", "First push to GitHub (branch main)")],
                "explanation": (
                    "The repository is initialised with 'main' as the default branch, all project files are staged "
                    "(the .gitignore keeps .dk/, model/ and secrets out, which 'git status' confirms) and committed. "
                    "The remote 'origin' points to the empty public GitHub repository and 'git push -u origin main' "
                    "uploads the commit and sets up tracking. Authentication used the Git Credential Manager that "
                    "was already configured on this computer (GCM_INTERACTIVE=never makes the command fail instead "
                    "of waiting for a login window). The one remaining warning in the commit screenshot is about a screenshot "
                    "script saved with Windows line endings and is harmless."
                ),
            },
            {
                "title": "Step 3: Jenkins is triggered once a push is made to the repository",
                "figures": [("web19_pipeline_graph_build1.png", "Build #1 'Started by an SCM change' for commit 9b87c83"),
                            ("web18_console_build1.png", "Build #1 console: Jenkinsfile obtained from GitHub and code checked out")],
                "explanation": (
                    "Jenkins was started after the first push. Within one minute the Poll SCM trigger found the new "
                    "branch on GitHub and started build #1 by itself: the build page says 'Started by an SCM change' "
                    "and shows the revision 9b87c83 from https://github.com/umer227/mlops-project-1.git. The console "
                    "shows that Jenkins first reads the Jenkinsfile from Git ('Obtained Jenkinsfile from git'), then "
                    "clones the repository into its workspace and checks out exactly the pushed commit. Nobody "
                    "clicked 'Build Now'."
                ),
            },
            {
                "title": "Step 4: Jenkins builds a Docker image for the application",
                "figures": [("web17_stage_view_build1_table.png", "Stage view of build #1: all stages green, Docker Hub stage skipped"),
                            ("web21_console_build1_deploy.png", "Smoke test of the new image, then push to the registry")],
                "explanation": (
                    "The stage view shows each pipeline stage with its duration. Build #1 took 4 min 40 s; most of "
                    "it was the first 'pip install' in the Jenkins workspace (2 min 26 s) and the first Docker build "
                    "(1 min 24 s) because nothing was cached yet. 'Push to Docker Hub' is white because it was "
                    "skipped (no Docker Hub account is configured). After 'docker build' the image p1-flask-app:1 is "
                    "started as a temporary container p1-smoke-1 on the p1-net network; Jenkins reaches it by name, "
                    "gets {\"status\":\"ok\",\"version\":\"1\"} from /health, finds the welcome message on the home "
                    "page and gets the prediction 'virginica' from /predict. Only then is the image tagged for the "
                    "registry and pushed. The temporary container is always removed in the stage's post block."
                ),
            },
            {
                "title": "Step 5: Jenkins deploys the image",
                "commands": ['docker ps --filter name=^/p1- --format "table {{.Names}}\\t{{.Image}}\\t{{.Status}}\\t{{.Ports}}"',
                             "Invoke-RestMethod http://127.0.0.1:5015/v2/_catalog | ConvertTo-Json -Compress",
                             "Invoke-RestMethod http://127.0.0.1:5015/v2/p1-flask-app/tags/list | ConvertTo-Json -Compress",
                             "Invoke-RestMethod http://127.0.0.1:5011/health",
                             "$body = '{\"features\": [6.0, 2.7, 4.1, 1.3]}'",
                             "Invoke-RestMethod http://127.0.0.1:5011/predict -Method Post -ContentType application/json -Body $body"],
                "figures": [("fig22_deployment_check.png", "Deployed container, image in the registry, live API answering")],
                "explanation": (
                    "Jenkins pushed the image to the Docker registry p1-registry (the catalog lists p1-flask-app "
                    "with the tags '1' and 'latest') and started the container p1-flask-app from the registry image "
                    "localhost:5015/p1-flask-app:1 with a restart policy, a memory limit and the port "
                    "127.0.0.1:5011. The deployed app reports version 1 (the Jenkins build number) and predicts "
                    "'versicolor' for a versicolor flower. In the diagram Jenkins 'deploys the image to the "
                    "internet'; publishing to Docker Hub needs the owner's Docker Hub login, so it is prepared as "
                    "an optional stage, and for this local demonstration the image is published to a registry and "
                    "served on 127.0.0.1."
                ),
            },
            {
                "title": "Step 6: End users access the application",
                "figures": [("web23_app_build1.png", "End user view: http://127.0.0.1:5011 served by the Jenkins deployment (build 1)")],
                "explanation": (
                    "Opening http://127.0.0.1:5011 in the browser shows the welcome message \"Welcome M. Umer to "
                    "this MLOPS Class.\", the label 'version 1' (deployed by Jenkins build #1) and 'model: loaded'. "
                    "The same address serves the JSON API (/health and /predict); a Postman collection with these "
                    "requests is included in docs/p1-flask-app.postman_collection.json."
                ),
            },
        ],
    },
    {
        "title": "Part 4: Complete Loop – a New Commit is Deployed Automatically",
        "steps": [
            {
                "title": "Step 4.1: Developer changes the code and pushes it",
                "commands": ["git diff --stat", "git add app.py Jenkinsfile tests/test_app.py",
                             'git commit -m "Show model accuracy on the home page; raise app memory limit to 384m"',
                             "git push origin main", "git log --oneline -3"],
                "figures": [("fig24_git_push_change.png", "Second commit ed3b316 pushed to GitHub")],
                "explanation": (
                    "To prove the whole cycle, a real change was made, tested locally and pushed: the home page now "
                    "also shows the model accuracy (with a matching test). Two problems seen in build #1 were fixed "
                    "in the same commit: the deployed container used 197 MiB of its 256 MiB memory limit, so the "
                    "limit was raised to 384 MiB, and the Jenkins console was full of trace lines from "
                    "'source .dk/bin/activate', so the pipeline now calls .dk/bin/pip, .dk/bin/pytest and "
                    ".dk/bin/python directly."
                ),
            },
            {
                "title": "Step 4.2: Jenkins detects the push and runs the pipeline again",
                "figures": [("web25_polling_log.png", "Polling log: new revision ed3b316 found on GitHub"),
                            ("web26_changes_build2.png", "Build #2 started by an SCM change, with the commit in its change list"),
                            ("web27_stage_view_build2_table.png", "Stage view: build #2 (1 commit) after build #1"),
                            ("web28_test_report_build2.png", "JUnit test results of build #2: 5 tests passed")],
                "explanation": (
                    "The polling log of build #2 shows Jenkins running 'git ls-remote' against GitHub, comparing "
                    "the last built revision 9b87c83 with the new head ed3b316 and therefore starting a build. The "
                    "build page lists the pushed commit and its author. Build #2 took only 1 min 24 s because the "
                    "workspace virtual environment and the Docker layer cache were reused. The test report "
                    "published by the 'junit' step shows all five tests passing."
                ),
            },
            {
                "title": "Step 4.3: The new version is deployed and visible to end users",
                "commands": ['$b = Invoke-RestMethod "http://127.0.0.1:8095/job/p1-flask-cicd/api/json?tree=builds[number,result]"',
                             "$b.builds | Format-Table number, result",
                             'docker ps --filter name=^/p1-flask-app --format "{{.Names}} | {{.Image}} | {{.Status}}"',
                             "Invoke-RestMethod http://127.0.0.1:5011/health",
                             "Invoke-RestMethod http://127.0.0.1:5015/v2/p1-flask-app/tags/list | ConvertTo-Json -Compress"],
                "figures": [("web29_console_build2_end.png", "Build #2 console: deployment verified, Finished: SUCCESS"),
                            ("fig29_after_redeploy.png", "Both builds successful; the running container is now image :2"),
                            ("web30_app_build2.png", "End user view after the push: version 2 with the model accuracy"),
                            ("web31_app_health.png", "http://127.0.0.1:5011/health reports version 2")],
                "explanation": (
                    "The 'Verify Deployment' stage waited until /health of the new container reported version 2 "
                    "and the build finished with SUCCESS. The Jenkins API shows builds #1 and #2 as successful, the "
                    "container p1-flask-app now runs localhost:5015/p1-flask-app:2 and is healthy, and the registry "
                    "holds the tags 1, 2 and latest (so an older version could be redeployed quickly). End users "
                    "see the new page with 'version 2' and 'Iris RandomForest, test accuracy 0.9667' without any "
                    "manual step after 'git push'."
                ),
            },
        ],
    },
    {
        "title": "Part 5: Problems Faced and Solutions, Conclusion",
        "steps": [
            {
                "title": "Problems faced and how they were solved",
                "bullets": [
                    "Docker permission denied inside Jenkins: the socket is root:root 660, fixed with '--group-add 0' instead of running Jenkins as root.",
                    "No public URL for a GitHub webhook (Jenkins is only on 127.0.0.1): used the Poll SCM trigger, which gives the same push → build behaviour.",
                    "Git CRLF warnings (core.autocrlf=true): added .gitattributes with LF endings; also correct for the Linux Jenkins agent.",
                    "Screenshot script turned '$x = ...' lines into empty assignments (| Out-Host): commands now run in a dot-sourced block.",
                    "1366 px wide screen: long PowerShell commands were cut off in screenshots, so they were split into shorter lines.",
                    "Container close to its memory limit (197/256 MiB) and noisy Jenkins logs: fixed in commit ed3b316 and deployed automatically by build #2.",
                    "Only 8 GB RAM: Jenkins heap 384 MB and 1 GB limit, app 384 MB, registry 128 MB, one executor.",
                    "Docker Hub push needs a personal login: implemented as an optional stage that is skipped until the credential exists.",
                ],
            },
            {
                "title": "Conclusion",
                "figures": [("web32_github_repo.png", "Final GitHub repository https://github.com/umer227/mlops-project-1")],
                "explanation": (
                    "The project implements every component of the assignment: app.py, requirements.txt, "
                    "Dockerfile, Jenkinsfile, .gitignore, .dockerignore and the .dk virtual environment, plus the "
                    "model wrapped in the Flask API from the diagram. The full workflow was demonstrated twice with "
                    "real pushes: the developer pushes to GitHub, Jenkins detects the change, tests the code, "
                    "trains the model, builds and smoke-tests the Docker image, publishes it to a registry and "
                    "deploys it, and end users immediately see the new version of \"Welcome M. Umer to this MLOPS "
                    "Class.\" at http://127.0.0.1:5011."
                ),
            },
        ],
    },
]
