from zapv2 import ZAPv2
import time
import json
import os
import sys

API_KEY="smart-security-key"

# OWASP Benchmark needs no authentication (unlike DVWA/WebGoat/Mutillidae),
# so this script is run_scan.py's spider+active-scan loop unchanged, just
# pointed at the Benchmark root. The labeling join against the ground-truth
# expectedresults CSV happens in attach_benchmark_labels.py afterward, not
# here -- keeping this script identical to run_scan.py's contract (same
# usage, same output shape) means it slots into the existing pipeline as a
# drop-in target rather than a special case.

if len(sys.argv) < 3:
    print(
        "Usage: python run_scan_benchmark.py <name> <url>"
    )
    print(
        "Example: python run_scan_benchmark.py benchmark https://localhost:8443/benchmark"
    )
    exit()

NAME=sys.argv[1]
TARGET=sys.argv[2]
OUTPUT=f"raw/zap_reports/{NAME}/scan.json"

os.makedirs(
    f"raw/zap_reports/{NAME}",
    exist_ok=True
)

zap=ZAPv2(
    apikey=API_KEY,
    proxies={
        "http":"http://127.0.0.1:8080",
        "https":"http://127.0.0.1:8080"
    }
)

print("[+] Target:", TARGET)

# Benchmark serves HTTPS on a self-signed cert (8443) -- if your ZAP daemon
# is set to validate certs strictly, the spider/active scan will silently
# skip pages. Most local ZAP setups already disable cert validation for
# scanning; if alerts come back near-zero, check ZAP's
# "Options > Network > Server Certificates" first.

# Spider
print("[+] Spider")
sid=zap.spider.scan(TARGET)
while int(zap.spider.status(sid)) < 100:
    print(
        "Spider:",
        zap.spider.status(sid)
    )
    time.sleep(5)

# Active scan
print("[+] Active scan")
sid=zap.ascan.scan(TARGET)
while int(zap.ascan.status(sid)) < 100:
    print(
        "Active:",
        zap.ascan.status(sid)
    )
    time.sleep(10)

alerts=zap.core.alerts()

with open(
    OUTPUT,
    "w"
) as f:
    json.dump(
        alerts,
        f,
        indent=4
    )

print(
    "[+] Saved",
    len(alerts),
    "alerts"
)
print(
    OUTPUT
)
