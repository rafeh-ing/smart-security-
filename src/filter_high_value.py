import json
from pathlib import Path


INPUT = Path("processed/filtered/security_alerts.json")
OUTPUT = Path("processed/filtered/high_value.json")


KEEP = [
    "Cross Site Scripting",
    "XSS",
    "SQL Injection",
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
    "IDOR",
    "Directory Browsing",
]


data = json.load(open(INPUT))

result = []

for item in data:
    alert = item.get("alert", "")

    if any(
        keyword.lower() in alert.lower()
        for keyword in KEEP
    ):
        result.append(item)


Path(OUTPUT).parent.mkdir(
    exist_ok=True
)

json.dump(
    result,
    open(OUTPUT, "w"),
    indent=2
)

print("Input:", len(data))
print("High value:", len(result))
