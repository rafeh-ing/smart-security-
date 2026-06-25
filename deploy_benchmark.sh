#!/usr/bin/env bash
# Deploy OWASP Benchmark (BenchmarkJava) via the maintained owasp/benchmark
# Docker image. Pulls, builds from source inside the container, and starts
# Tomcat on 8443. First run takes a while (Maven build); later runs are fast.
#
# Usage:
#   bash deploy_benchmark.sh
#
# Once running, verify with:
#   curl -sk https://localhost:8443/benchmark/ | head -20
#
# The expected-results ground truth CSV is NOT inside the running container --
# pull it straight from the source repo to keep it in sync with whatever
# version the image builds:
#   curl -o expectedresults.csv \
#     https://raw.githubusercontent.com/OWASP-Benchmark/BenchmarkJava/master/expectedresults-1.2.csv
#
# If you're already running other ZAP-scanned apps on 8080/8081 etc., 8443
# shouldn't collide -- adjust -p if it does.
#
# NOTE on this script's history: an earlier version used `docker run -d`
# with no explicit command, relying on the image's default CMD. On at
# least one machine that resolved to a bare /bin/bash with nothing to do,
# which exits instantly under -d (no TTY, no stdin) -- container shows
# "Exited (0)" immediately with empty logs. This version removes any
# stale exited container first, then runs attached (-i, foreground) so
# the build's actual output is visible and failures are obvious instead
# of silent.

set -euo pipefail

CONTAINER_NAME="owasp-benchmark"
PORT="8443"

EXISTING_STATUS=$(docker ps -a --filter "name=^${CONTAINER_NAME}$" --format '{{.Status}}' || true)

if [[ -n "$EXISTING_STATUS" ]]; then
    if [[ "$EXISTING_STATUS" == Up* ]]; then
        echo "[+] Container '$CONTAINER_NAME' is already running."
        echo "[+] If it's not yet serving Benchmark, check: docker logs -f $CONTAINER_NAME"
        exit 0
    else
        echo "[!] Found a stopped/exited '$CONTAINER_NAME' container (status: $EXISTING_STATUS)."
        echo "[+] Removing it so we can start fresh..."
        docker rm "$CONTAINER_NAME"
    fi
fi

echo "[+] Starting owasp/benchmark attached (-i) per the image's documented"
echo "    invocation. This runs in your CURRENT terminal -- you'll see the"
echo "    Maven build output live. First run can take 10-20+ min."
echo "[+] Leave this terminal open. Open a NEW terminal tab/window to keep"
echo "    working, or once you see Tomcat fully start, Ctrl+C is safe --"
echo "    the run_scan script only needs port ${PORT} to be listening, and"
echo "    detaching this script does not stop the underlying build once"
echo "    Tomcat itself is up (verify with deploy_benchmark_check.sh)."
echo

docker run -i \
    --name "$CONTAINER_NAME" \
    -p "${PORT}:8443" \
    owasp/benchmark
