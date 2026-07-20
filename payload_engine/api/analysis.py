import json
from pathlib import Path


def analyze_scan(scan_json):

    scan_json = Path(scan_json)

    alerts = json.loads(scan_json.read_text())

    results = []

    for alert in alerts:

        results.append({

            "alert": alert.get("alert"),

            "risk": alert.get("risk"),

            "url": alert.get("url"),

            "parameter": alert.get("param"),

            "evidence": alert.get("evidence")

        })

    return results
