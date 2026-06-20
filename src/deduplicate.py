import json
import os


INPUT = "processed/merged/all_alerts.json"

OUTPUT = "processed/deduplicated/unique_alerts.json"


os.makedirs(
    "processed/deduplicated",
    exist_ok=True
)


with open(INPUT) as f:
    alerts = json.load(f)


seen = set()
unique = []


for a in alerts:

    key = (
        a.get("alert",""),
        a.get("url",""),
        a.get("param",""),
        a.get("method",""),
        a.get("application","")
    )


    if key not in seen:
        seen.add(key)
        unique.append(a)



with open(OUTPUT, "w") as f:
    json.dump(
        unique,
        f,
        indent=2
    )


print("[+] Original:", len(alerts))
print("[+] Unique:", len(unique))
print("[+] Saved:", OUTPUT)
