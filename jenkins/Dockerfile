# Jenkins LTS + Docker CLI + Python, so the pipeline can test the app and build/run Docker images
FROM docker:29-cli AS dockercli

FROM jenkins/jenkins:lts
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip curl \
 && rm -rf /var/lib/apt/lists/*
COPY --from=dockercli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=dockercli /usr/local/libexec/docker/cli-plugins/docker-buildx /usr/local/libexec/docker/cli-plugins/docker-buildx

USER jenkins
# no setup wizard (local demo, UI only on 127.0.0.1); small heap for an 8 GB laptop
ENV JAVA_OPTS="-Xmx384m -Djenkins.install.runSetupWizard=false -Dhudson.model.UpdateCenter.never=true"
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
COPY init.groovy.d/ /usr/share/jenkins/ref/init.groovy.d/
