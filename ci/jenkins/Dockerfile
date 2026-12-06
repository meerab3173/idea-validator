# Local Jenkins for the delivery pipeline demo: Jenkins + Docker CLI + kubectl + Python test deps.
# Build:  docker build -t iv-jenkins ci/jenkins
FROM jenkins/jenkins:lts-jdk17
USER root
COPY --from=docker:27-cli /usr/local/bin/docker /usr/local/bin/docker
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-venv curl ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && curl -fsSLo /usr/local/bin/kubectl "https://dl.k8s.io/release/$(curl -fsSL https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl" \
 && chmod +x /usr/local/bin/kubectl \
 && python3 -m venv /opt/py \
 && /opt/py/bin/pip install --no-cache-dir --timeout 120 --retries 10 pytest==8.3.3 pydantic==2.9.2 PyYAML==6.0.2 fastapi==0.115.0 httpx==0.27.2
ENV PATH="/opt/py/bin:${PATH}"
USER jenkins
RUN jenkins-plugin-cli --plugins workflow-aggregator git timestamper pipeline-stage-view
ENV JAVA_OPTS="-Djenkins.install.runSetupWizard=false"
