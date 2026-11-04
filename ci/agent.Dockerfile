FROM jenkins/inbound-agent:latest-jdk21

# Docker CLI
COPY --from=docker:cli /usr/local/bin/docker /usr/local/bin/docker

USER root

# Install Python and required utilities
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-venv \
        git \
        curl \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Create an isolated environment for security tools
RUN python3 -m venv /opt/security-tools \
    && /opt/security-tools/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/security-tools/bin/pip install --no-cache-dir \
        bandit \
        pip-audit \
        checkov

# Make security tools available through PATH
ENV PATH="/opt/security-tools/bin:${PATH}"

USER jenkins
