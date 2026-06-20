import json
from pathlib import Path


INPUT = Path("processed/filtered/security_alerts.json")
OUTPUT = Path("processed/ml/ml_candidates.json")


KEEP = [
    "SQL Injection",
    "Cross Site Scripting",
    "Command Injection",
    "OS Command",
    "Path Traversal",
    "Remote File Inclusion",
    "Server Side Request Forgery",
    "SSRF",
    "XML External Entity",
    "XXE",
    "Authentication",
    "Authorization",
    "Access Control",
    "Directory Traversing",
]


data = json.load(open(INPUT))

result = []

for item in data:
    alert = item.get("alert","")

    # remove weak passive alerts
    if "Directory Browsing" in alert:
        continue

    if any(k.lower() in alert.lower() for k in KEEP):
        result.append(item)


json.dump(
    result,
    open(OUTPUT,"w"),
    indent=2
)

print("Input:",len(data))
print("ML candidates:",len(result))
