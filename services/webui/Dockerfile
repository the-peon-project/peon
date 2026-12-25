# =============================================================================
# PEON Dashboard - Multi-stage Docker Build
# =============================================================================
# BASE: Node.js for frontend build
FROM node:20-alpine AS frontend-builder

WORKDIR /build/frontend

# Copy package files (plus the committed lockfile) for dependency caching.
# `npm ci` installs the locked tree exactly — no fresh resolution, no
# `npm install --force`. The tree contains one declared peer-dep mismatch
# (react-day-picker@8 declares a react <=18 peer; the project runs react 19),
# so ci needs --legacy-peer-deps to accept the locked tree. Upgrading
# react-day-picker to v9 (react 19 native) removes the need for this flag.
COPY frontend/package.json frontend/package-lock.json ./

# Install dependencies exactly as locked
RUN npm ci --legacy-peer-deps --no-audit --no-fund

# Copy frontend source
COPY frontend/ ./

# Build production frontend
ARG REACT_APP_BACKEND_URL=""
ENV REACT_APP_BACKEND_URL=${REACT_APP_BACKEND_URL}
RUN npm run build

# =============================================================================
# RUNTIME: Python for backend + static frontend
FROM python:3.14-slim

# CONTAINER: Configuration labels
LABEL "com.peon.description"="PEON Dashboard - Game Server Management"
LABEL "com.peon.type"="webapp"
LABEL "maintainer"="PEON Project"

# VERSION: Build arguments
ARG VERSION=dev
ENV VERSION=${VERSION}
ENV CONTAINER_TYPE="webapp"

# BRANDING: MOTD
# NOTE: the backend is only reachable at 127.0.0.1:8001 from INSIDE this
# container; the public surface is nginx on :80 (frontend + /api proxy).
RUN printf '%s\n' \
    '╔═══════════════════════════════════════════════════════════╗' \
    '║                      PEON DASHBOARD                       ║' \
    '║              Game Server Management System                ║' \
    '╠═══════════════════════════════════════════════════════════╣' \
    "║  Version: ${VERSION}" \
    '║  Public: http://<host>:80 (frontend, /api proxy)          ║' \
    '║  Backend (in-container): 127.0.0.1:8001                   ║' \
    '╚═══════════════════════════════════════════════════════════╝' \
    > /etc/motd \
    && echo "cat /etc/motd" >> /etc/bash.bashrc

# OS: Update and install required packages (trixie: use the image's native sources.list)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    procps \
    nginx \
    && rm -rf /var/lib/apt/lists/*

# PYTHON: Install Python dependencies
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN /usr/local/bin/python -m pip install --upgrade pip && \
    /usr/local/bin/python -m pip install --no-cache-dir -r requirements.txt

# APPLICATION: Copy backend code
COPY backend/ ./

# FRONTEND: Copy built static files
COPY --from=frontend-builder /build/frontend/build /app/frontend/build

# NGINX: Configure for serving frontend + proxy to backend
RUN echo 'server { \n\
    listen 80; \n\
    listen [::]:80; \n\
    server_name _; \n\
    \n\
    # Frontend static files \n\
    location / { \n\
        root /app/frontend/build; \n\
        index index.html; \n\
        try_files $uri $uri/ /index.html; \n\
    } \n\
    \n\
    # Backend API proxy \n\
    location /api { \n\
        proxy_pass http://127.0.0.1:8001; \n\
        proxy_http_version 1.1; \n\
        proxy_set_header Upgrade $http_upgrade; \n\
        proxy_set_header Connection "upgrade"; \n\
        proxy_set_header Host $host; \n\
        proxy_set_header X-Real-IP $remote_addr; \n\
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; \n\
        proxy_read_timeout 86400; \n\
    } \n\
    \n\
    # Game logos (dynamic backend resolver + cache) \n\
    location /game-logos/ { \n\
        proxy_pass http://127.0.0.1:8001/game-logos/; \n\
        proxy_set_header Host $host; \n\
        proxy_set_header X-Real-IP $remote_addr; \n\
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; \n\
        proxy_read_timeout 60; \n\
    } \n\
}' > /etc/nginx/sites-available/default

# DATA: Create data directory for SQLite database
RUN mkdir -p /data
ENV DATABASE_PATH=/data/peon.db

# LOGGING: Configure logging to stdout
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

# WORKDIR: Set working directory
WORKDIR /app

# INIT: Startup script (readiness polling, clean shutdown propagation)
COPY init.sh /init.sh
RUN chmod +x /init.sh

# HEALTHCHECK
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD ["curl", "-f", "http://localhost:8001/api/system/status"]

# EXPOSE: Ports (80 is the public surface; 8001 is the in-container backend)
EXPOSE 80 8001

# VOLUME: Persistent data
VOLUME ["/data"]

# CMD: Start the application
CMD ["/bin/bash", "/init.sh"]
