# MLOps Project 1 – Flask app deployed with Git, Jenkins and Docker

Displays **"Welcome M. Umer to this MLOPS Class."** and serves an Iris model through a Flask API.
Every push to `main` is picked up by Jenkins, tested, built into a Docker image, pushed to a registry
and deployed as the container `p1-flask-app` on http://127.0.0.1:5011.

(The full step-by-step guide is added at the end of the project.)
