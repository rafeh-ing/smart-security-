#!/usr/bin/env bash
# Run this from a SECOND terminal while deploy_benchmark.sh is running
# attached in the first one. Checks whether Tomcat/Benchmark has come up
# on port 8443 yet, without interfering with the attached build process.
#
# Usage:
#   bash deploy_benchmark_check.sh

set -uo pipefail

PORT="8443"

echo "[+] Container status:"
docker ps -a --filter "name=owasp-benchmark" --format 'table {{.Names}}\t{{.Status}}'
echo

echo "[+] Last 20 lines of container logs:"
docker logs --tail 20 owasp-benchmark
echo

if curl -sk "https://localhost:${PORT}/benchmark/" -o /dev/null; then
    echo "[+] Benchmark IS reachable: https://localhost:${PORT}/benchmark/"
else
    echo "[!] Benchmark not reachable yet on port ${PORT}. Still building, most likely."
fi
