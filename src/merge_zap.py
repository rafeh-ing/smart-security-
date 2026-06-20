import json
from pathlib import Path


INPUT = Path("raw/zap_reports")
OUTPUT = Path("processed/merged/all_alerts.json")


OUTPUT.parent.mkdir(parents=True, exist_ok=True)

all_alerts = []


def detect_application(file, site):

    name = file.parent.name

    # folder names are better than localhost
    if name not in ["zap_reports", "."]:
        return name

    host = site.get("@host", "unknown")

    return host



for file in INPUT.rglob("*.json"):

    print(f"[+] Loading: {file}")

    with open(file) as f:
        data = json.load(f)


    # Standard ZAP report
    if isinstance(data, dict) and "site" in data:

        for site in data.get("site", []):

            app = detect_application(file, site)

            for alert in site.get("alerts", []):

                all_alerts.append({

                    "alert": alert.get("name",""),

                    "risk": alert.get("riskcode",""),

                    "confidence": alert.get("confidence",""),

                    "description": alert.get("desc",""),

                    "solution": alert.get("solution",""),

                    "reference": alert.get("reference",""),

                    "url": alert.get("url",""),

                    "param": alert.get("param",""),

                    "attack": alert.get("attack",""),

                    "evidence": alert.get("evidence",""),

                    "pluginId": alert.get("pluginId",""),

                    "application": app,

                    "dataset_source": "self_scan",

                    "source_file": file.name
                })


    # Already parsed JSON
    elif isinstance(data, list):

        for alert in data:

            if isinstance(alert, dict):

                alert["source_file"] = file.name
                alert["dataset_source"] = "self_scan"


                if "application" not in alert:
                    alert["application"] = file.parent.name


                all_alerts.append(alert)



with open(OUTPUT,"w") as f:

    json.dump(
        all_alerts,
        f,
        indent=2
    )


print(f"[+] Total alerts: {len(all_alerts)}")
print(f"[+] Saved: {OUTPUT}")
