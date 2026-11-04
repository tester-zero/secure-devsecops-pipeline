# Jenkins inbound agent with Java 21
FROM jenkins/inbound-agent:latest-jdk21

# Copy Docker CLI without installing a Docker daemon
COPY --from=docker:cli /usr/local/bin/docker /usr/local/bin/docker

USER root

# Install Python and basic development tools
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-venv \
        python3-pip \
        git \
        curl \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Return to the non-root Jenkins agent user
USER jenkins
