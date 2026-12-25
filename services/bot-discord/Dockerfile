# Base image: debian slim (trixie)
FROM python:3.14-slim
# Build information
LABEL "com.peon.description"="Peon Bot - Discord"
LABEL "maintainer"="Umlatt <richard@lazylionconsulting.com>"
# Version: build-time version tag (default keeps untagged local builds reproducible)
ARG VERSION=dev
ENV CONTAINER_TYPE="bot.discord"
ENV VERSION=${VERSION}
# Copy "branding" stuff
COPY ./media/motd /etc/motd
RUN echo "cat /etc/motd" >> /etc/bash.bashrc
# Install python requirements
COPY ./requirements.txt /app/requirements.txt
# Update pip and install required python modules
RUN /usr/local/bin/python -m pip install --upgrade pip \
    && pip install --no-cache-dir --upgrade -r /app/requirements.txt \
    && rm -rf /app/requirements.txt
# DEBUG: optional tooling, off by default in production images.
# Build with --build-arg DEBUG=1 to include it.
ARG DEBUG=0
RUN if [ "$DEBUG" = "1" ]; then \
        apt-get update \
        && apt-get install -y --no-install-recommends procps iputils-ping dnsutils vim \
        && rm -rf /var/lib/apt/lists/*; \
    fi
# Start the app called api
COPY ./app /app
# Move to working directory
WORKDIR /app
RUN echo "VERSION=${VERSION}" >> /etc/environment
# Start application
CMD ["/bin/sh", "-c","python3 main.py"]
# HEALTHCHECK: the bot is a long-running Python process with no HTTP
# endpoint; verify the entrypoint (PID 1) is still alive.
HEALTHCHECK --interval=60s --timeout=10s --start-period=15s --retries=3 \
    CMD ["sh", "-c", "grep -qs main.py /proc/1/cmdline"]
