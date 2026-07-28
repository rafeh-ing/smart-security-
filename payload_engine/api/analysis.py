import json
from pathlib import Path

import joblib
import pandas as pd

# ---------------------------------------
# Load ML model once
# ---------------------------------------

MODEL = joblib.load("models/xgboost.pkl")

FEATURES = list(MODEL.feature_names_in_)


# ---------------------------------------
# Feature extraction
# ---------------------------------------

def extract_features(alert):

    url = str(alert.get("url", ""))

    evidence = str(alert.get("evidence", ""))

    risk = str(alert.get("risk", "")).lower()

    category = str(alert.get("category", "Other"))

    f = {}

    # -----------------------------
    # Basic features
    # -----------------------------

    risk_map = {
        "informational": 0,
        "low": 1,
        "medium": 2,
        "high": 3,
    }

    f["risk_score"] = risk_map.get(risk, 0)

    confidence = str(alert.get("confidence", "")).lower()

    conf_map = {
        "low": 0.33,
        "medium": 0.66,
        "high": 1.0,
    }

    f["confidence_score"] = conf_map.get(confidence, 0.5)

    f["evidence_length"] = len(evidence)

    f["has_evidence"] = int(bool(evidence))

    f["payload_reflected"] = int(
        evidence != "" and evidence.lower() in str(alert.get("responseBody", "")).lower()
    )

    f["has_xss_marker"] = int(
        "<script" in evidence.lower()
        or "alert(" in evidence.lower()
        or "onerror" in evidence.lower()
    )

    f["alerts_on_endpoint"] = 1

    f["distinct_params_on_endpoint"] = 1

    f["has_cwe"] = int(bool(alert.get("cweid")))

    # -----------------------------
    # HTTP Method
    # -----------------------------

    method = str(alert.get("method", "UNKNOWN")).upper()

    f["method_GET"] = int(method == "GET")

    f["method_POST"] = int(method == "POST")

    f["method_UNKNOWN"] = int(
        method not in ["GET", "POST"]
    )

    # -----------------------------
    # Parameter location
    # -----------------------------

    if "?" in url:
        location = "query"
    else:
        location = "body"

    f["param_loc_query"] = int(location == "query")

    f["param_loc_body_or_header"] = int(location != "query")

    # -----------------------------
    # Categories
    # -----------------------------

    categories = [
        "Authentication/Session",
        "Information Disclosure",
        "Other",
        "Security Configuration",
        "Security Header",
        "cmdi",
        "crypto",
        "hash",
        "ldapi",
        "pathtraver",
        "securecookie",
        "sqli",
        "trustbound",
        "weakrand",
        "xpathi",
        "xss",
    ]

    for c in categories:

        f[f"cat_{c}"] = int(category == c)

    # -----------------------------
    # Source
    # -----------------------------

    f["source_owasp_benchmark"] = 0

    f["source_self_scan"] = 1

    return f


# ---------------------------------------
# Main Analysis
# ---------------------------------------

def analyze_scan(scan_json):

    scan_json = Path(scan_json)

    alerts = json.loads(scan_json.read_text())

    results = []

    for alert in alerts:

        features = extract_features(alert)

        X = pd.DataFrame([features])

        X = X.reindex(columns=FEATURES, fill_value=0)

        prediction = int(MODEL.predict(X)[0])

        probability = float(MODEL.predict_proba(X)[0][1])

        row = {

            "alert": alert.get("alert"),

            "risk": alert.get("risk"),

            "url": alert.get("url"),

            "parameter": alert.get("param"),

            "evidence": alert.get("evidence"),

            "prediction": prediction,

            "probability": probability,

            "category": alert.get("category", "Other"),

            "confidence": alert.get("confidence", ""),

            "features": features,

        }

        results.append(row)

    return results
