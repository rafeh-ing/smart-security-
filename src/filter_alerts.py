import json
from pathlib import Path


INPUT = Path("processed/deduplicated/unique_alerts.json")
OUTPUT = Path("processed/filtered/security_alerts.json")


KEEP = [
    "SQL Injection",
    "Cross Site Scripting",
    "Command Injection",
    "Path Traversal",
    "Remote File Inclusion",
    "Server Side Request Forgery",
    "XML External Entity",
    "Authentication",
    "Authorization",
    "CSRF",
    "Directory Browsing",
    "Application Error Disclosure",
    "Information Disclosure",
    "Cookie",
]


data = json.load(open(INPUT))


filtered = []

for alert in data:
    name = alert.get("alert", "")
    
    if any(x.lower() in name.lower() for x in KEEP):
        filtered.append(alert)


OUTPUT.parent.mkdir(exist_ok=True)

json.dump(
    filtered,
    open(OUTPUT, "w"),
    indent=2
)


print("Original:", len(data))
print("Filtered:", len(filtered))
