#!/bin/bash
# PEON Dashboard startup: run the backend (uvicorn) + nginx, wait for the
# backend to be ready (polling, not a fixed sleep), and propagate the exit
# status of whichever process dies first.
set -u

echo "Starting PEON Dashboard v${VERSION:-dev}..."
cat /etc/motd

cd /app/backend
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --log-level info &
BACKEND_PID=$!

# Readiness wait: poll the backend status endpoint (max ~30s) instead of a
# fixed sleep, so nginx never fronts a half-started API.
for _ in $(seq 1 30); do
    if curl -sf http://127.0.0.1:8001/api/system/status >/dev/null 2>&1; then
        break
    fi
    if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo " [x] Backend process died during startup." >&2
        wait "$BACKEND_PID"
        exit $?
    fi
    sleep 1
done

nginx -g "daemon off;" &
NGINX_PID=$!

echo "PEON Dashboard started successfully!"

# Wait for either process to exit; when one does, clean up the other and
# exit with the status of the process that exited first.
wait -n "$BACKEND_PID" "$NGINX_PID"
STATUS=$?
kill "$BACKEND_PID" "$NGINX_PID" 2>/dev/null
wait "$BACKEND_PID" "$NGINX_PID" 2>/dev/null
exit "$STATUS"
