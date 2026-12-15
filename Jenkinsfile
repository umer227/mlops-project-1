// MLOps Project 1 - CI/CD pipeline: Git -> Jenkins -> Docker
// Triggered by every push to GitHub (Poll SCM), builds the Flask app image and deploys it.
pipeline {
    agent any

    options {
        buildDiscarder(logRotator(numToKeepStr: '15'))
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
    }

    // diagram step 3: Jenkins is triggered once a push is made to the repository
    triggers { pollSCM('* * * * *') }

    environment {
        IMAGE         = 'p1-flask-app'
        REGISTRY      = 'localhost:5015'          // p1-registry container (Docker registry)
        APP_CONTAINER = 'p1-flask-app'
        APP_PORT      = '5011'                    // http://127.0.0.1:5011
        NET           = 'p1-net'
        // set DOCKERHUB_REPO (e.g. umer227/p1-flask-app) and a 'dockerhub-creds' credential to also push to Docker Hub
        DOCKERHUB_REPO = "${env.DOCKERHUB_REPO ?: ''}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --pretty="Commit %h by %an: %s"'
            }
        }

        stage('Install & Test') {
            steps {
                sh '''
                    python3 -m venv .dk
                    . .dk/bin/activate
                    pip install -q --disable-pip-version-check -r requirements.txt
                    pytest -q --junitxml=test-results.xml
                '''
            }
            post { always { junit 'test-results.xml' } }
        }

        stage('Train Model') {
            steps {
                sh '. .dk/bin/activate && python train.py'
                archiveArtifacts artifacts: 'model/metrics.json', fingerprint: true
            }
        }

        // diagram step 4: Jenkins builds a Docker image for the application
        stage('Docker Build') {
            steps {
                sh '''
                    docker build --build-arg APP_VERSION=${BUILD_NUMBER} \
                        -t ${IMAGE}:${BUILD_NUMBER} -t ${IMAGE}:latest .
                    docker image ls ${IMAGE}
                '''
            }
        }

        stage('Smoke Test Image') {
            steps {
                sh '''
                    docker rm -f p1-smoke-${BUILD_NUMBER} >/dev/null 2>&1 || true
                    docker run -d --name p1-smoke-${BUILD_NUMBER} --network ${NET} ${IMAGE}:${BUILD_NUMBER}
                    for i in $(seq 1 30); do
                        curl -fs http://p1-smoke-${BUILD_NUMBER}:5000/health && break
                        sleep 1
                    done
                    echo
                    curl -fs http://p1-smoke-${BUILD_NUMBER}:5000/ | grep -o "Welcome M. Umer to this MLOPS Class."
                    curl -fs -X POST -H "Content-Type: application/json" \
                         -d '{"features":[6.7,3.0,5.2,2.3]}' http://p1-smoke-${BUILD_NUMBER}:5000/predict
                    echo
                '''
            }
            post { always { sh 'docker rm -f p1-smoke-${BUILD_NUMBER} >/dev/null 2>&1 || true' } }
        }

        // diagram step 5: Jenkins deploys the image (registry) ...
        stage('Push to Registry') {
            steps {
                sh '''
                    docker tag ${IMAGE}:${BUILD_NUMBER} ${REGISTRY}/${IMAGE}:${BUILD_NUMBER}
                    docker tag ${IMAGE}:${BUILD_NUMBER} ${REGISTRY}/${IMAGE}:latest
                    docker push ${REGISTRY}/${IMAGE}:${BUILD_NUMBER}
                    docker push ${REGISTRY}/${IMAGE}:latest
                '''
            }
        }

        stage('Push to Docker Hub') {
            when { expression { return env.DOCKERHUB_REPO?.trim() } }
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds',
                                                  usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                        echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                        docker tag ${IMAGE}:${BUILD_NUMBER} ${DOCKERHUB_REPO}:${BUILD_NUMBER}
                        docker push ${DOCKERHUB_REPO}:${BUILD_NUMBER}
                        docker logout
                    '''
                }
            }
        }

        // ... and runs it, so end users can open it (diagram step 6)
        stage('Deploy') {
            steps {
                sh '''
                    docker rm -f ${APP_CONTAINER} >/dev/null 2>&1 || true
                    docker run -d --name ${APP_CONTAINER} --restart unless-stopped \
                        --network ${NET} --memory 256m \
                        -p 127.0.0.1:${APP_PORT}:5000 \
                        ${REGISTRY}/${IMAGE}:${BUILD_NUMBER}
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    for i in $(seq 1 30); do
                        curl -fs http://${APP_CONTAINER}:5000/health | grep -q "\\"version\\":\\"${BUILD_NUMBER}\\"" && break
                        sleep 1
                    done
                    curl -fs http://${APP_CONTAINER}:5000/health
                    echo
                    docker ps --filter name=^/${APP_CONTAINER}$ --format "{{.Names}}  {{.Image}}  {{.Status}}  {{.Ports}}"
                '''
            }
        }
    }

    post {
        success {
            echo "Deployed build ${env.BUILD_NUMBER}: http://127.0.0.1:${env.APP_PORT}/"
            // keep only the last 3 local tags of this project's image
            sh '''
                old=$((BUILD_NUMBER - 3))
                if [ $old -gt 0 ]; then
                    docker rmi ${IMAGE}:${old} ${REGISTRY}/${IMAGE}:${old} >/dev/null 2>&1 || true
                fi
            '''
        }
        failure { echo 'Pipeline failed: the running app was left unchanged if the failure was before Deploy.' }
    }
}
