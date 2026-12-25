# BASE: Base image - Python (Debian + slim)
FROM python:3.14-slim
# CONTAINER: Configuration
LABEL "com.peon.description"="Peon Orchestrator"
LABEL "maintainer"="Umlatt <richard@lazylionconsulting.com>"
# VERSION: build-time version tag (default keeps untagged local builds reproducible)
ARG VERSION=dev
ENV CONTAINER_TYPE="orchestrator"
ENV VERSION=${VERSION}
# BRANDING: Copy branding into container
COPY ./media/motd /etc/motd
RUN echo "cat /etc/motd" >> /etc/bash.bashrc
# OS: Prepare the OS and middleware (trixie: use the image's native sources.list)
# DOCKER: only the docker CLI is needed (the orchestrator drives the host
# daemon through the bind-mounted socket); the daemon + containerd are NOT.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl gnupg lsb-release subversion zip \
    && curl -fsSL https://download.docker.com/linux/debian/gpg | gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg \
    && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/debian $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null \
    && apt-get update \
    && apt-get install -y --no-install-recommends docker-ce-cli \
    && rm -rf /var/lib/apt/lists/*
# DEBUG: optional tooling, off by default in production images.
# Build with --build-arg DEBUG=1 to include it.
ARG DEBUG=0
RUN if [ "$DEBUG" = "1" ]; then \
        apt-get update \
        && apt-get install -y --no-install-recommends procps iputils-ping dnsutils vim \
        && rm -rf /var/lib/apt/lists/*; \
    fi
# PYTHON
COPY ./requirements.txt /app/requirements.txt
RUN /usr/local/bin/python -m pip install --upgrade pip \
    && pip install --no-cache-dir --upgrade -r /app/requirements.txt \
    && rm -rf /app/requirements.txt
# APPLICATION
COPY ./app /app
WORKDIR /app
ENV PATH="/app/bin:${PATH}"
# BUILD ERROR NOTE: historically required peon-cli/bin to be bind-mounted into ./app build directory (e.g. `/home/USER/development/peon-cli/bin /home/USER/development/peon-orc/app/bin none bind 0 0`); app/bin now ships committed copies of peon/cli/bin instead, so this mount is no longer needed (see peon/services/orc/CLAUDE.md, "Warplan Source" section, for the known duplication this leaves behind)
RUN mkdir -p /app/bin/config && echo "/home/peon/servers/" > /app/bin/config/peon_dir
# BACKWARDS COMPATIBILITY
RUN echo "alias docker-compose='docker compose'" >> /etc/bash.bashrc \
    && echo "alias docker-compose='docker compose'" >> /etc/profile
# VERSION
RUN echo "VERSION=${VERSION}" >> /etc/environment
# Start application
COPY ./init /init
# HEALTHCHECK: the FastAPI API must accept connections on 5000
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD ["python", "-c", "import socket; socket.create_connection(('127.0.0.1', 5000), 5).close()"]
CMD ["/bin/bash","/init/peon.orc"]
