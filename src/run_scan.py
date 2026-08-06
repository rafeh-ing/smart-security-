from zapv2 import ZAPv2
import time
import json
import os
import sys


API_KEY = "smart-security-key"

if len(sys.argv) < 3:
    print("Usage: python run_scan.py <name> <url>")
    exit()

NAME = sys.argv[1]
TARGET = sys.argv[2]

OUTPUT = f"raw/zap_reports/{NAME}/scan.json"

os.makedirs(f"raw/zap_reports/{NAME}", exist_ok=True)

# ---- ZAP initialization with environment variables ----
ZAP_HOST = os.getenv("ZAP_HOST", "zap")
ZAP_PORT = os.getenv("ZAP_PORT", "8080")

zap = ZAPv2(
    apikey=API_KEY,
    proxies={
        "http": f"http://{ZAP_HOST}:{ZAP_PORT}",
        "https": f"http://{ZAP_HOST}:{ZAP_PORT}",
    },
)
# ------------------------------------------------------

print("[+] Target:", TARGET)

# Spider
print("[+] Spider")
sid = zap.spider.scan(TARGET)
while int(zap.spider.status(sid)) < 100:
    print("Spider:", zap.spider.status(sid))
    time.sleep(5)

# Active scan
print("[+] Active scan")
sid = zap.ascan.scan(TARGET)
while int(zap.ascan.status(sid)) < 100:
    print("Active:", zap.ascan.status(sid))
    time.sleep(10)

alerts = zap.core.alerts()

with open(OUTPUT, "w") as f:
    json.dump(alerts, f, indent=4)

print("[+] Saved", len(alerts), "alerts")
print(OUTPUT)
