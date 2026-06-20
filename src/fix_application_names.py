import json
from pathlib import Path


INPUT = Path("processed/deduplicated/unique_alerts.json")
OUTPUT = Path("processed/deduplicated/unique_alerts_fixed.json")


with open(INPUT) as f:
    data = json.load(f)


fixed = 0


for alert in data:

    if alert.get("source_file") == "dvwa_scan_001.json":

        if alert.get("application") in [
            "localhost",
            "archive.mozilla.org"
        ]:

            alert["application"] = "dvwa"
            fixed += 1


with open(OUTPUT, "w") as f:
    json.dump(
        data,
        f,
        indent=2
    )


print(f"Fixed: {fixed}")
print(f"Saved: {OUTPUT}")
