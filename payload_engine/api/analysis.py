from __future__ import annotations
import json
import logging
import os
import numpy as np
from pathlib import Path
from typing import Any
import joblib
import pandas as pd
from src.feature_utils import build_features

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger(__name__)
DEBUG = os.getenv("ML_DEBUG", "0") == "1"

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(os.getenv("ML_MODEL_PATH", ROOT / "models" / "xgboost_strict.pkl"))

MODEL = None
FEATURES = []
try:
    MODEL = joblib.load(MODEL_PATH)
    if hasattr(MODEL, "feature_names_in_"):
        FEATURES = list(MODEL.feature_names_in_)
    logger.info("Loaded model %s (%d features)", MODEL_PATH.name, len(FEATURES))
except Exception as exc:
    logger.exception("Unable to load model: %s", exc)
    MODEL = None
    FEATURES = []

def safe(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()

def lower(value: Any) -> str:
    return safe(value).lower()

def first_instance(alert: dict) -> dict:
    instances = alert.get("instances", [])
    if isinstance(instances, list) and len(instances) and isinstance(instances[0], dict):
        return instances[0]
    return {}

def get(alert: dict, *keys):
    inst = first_instance(alert)
    for key in keys:
        value = alert.get(key)
        if value not in ("", None):
            return value
    for key in keys:
        value = inst.get(key)
        if value not in ("", None):
            return value
    return ""

# ---------- Normalization (safer confidence) ----------
def normalize_risk(value: Any) -> str:
    s = lower(value)
    if "high" in s or s == "3":
        return "high"
    if "medium" in s or s == "2":
        return "medium"
    if "low" in s or s == "1":
        return "low"
    if "info" in s or "informational" in s or s == "0":
        return "informational"
    return "informational"

def normalize_confidence(value: Any) -> str:
    s = lower(value)
    if "confirmed" in s:
        return "confirmed"
    if "high" in s:
        return "high"
    if "medium" in s:
        return "medium"
    if "low" in s:
        return "low"
    if "false" in s:
        return "false positive"
    if s == "3":
        return "high"
    if s == "2":
        return "medium"
    if s == "1":
        return "low"
    if s == "0":
        return "false positive"
    return "medium"

# ---------- Category (preserve existing) ----------
def category_from_name(alert_name: str) -> str:
    name = lower(alert_name)
    if "sql" in name: return "sqli"
    if "cross site scripting" in name: return "xss"
    if "xss" in name: return "xss"
    if "command injection" in name: return "cmdi"
    if "directory traversal" in name: return "pathtraver"
    if "path traversal" in name: return "pathtraver"
    if "cookie" in name: return "securecookie"
    if "csrf" in name: return "Authentication/Session"
    if "information disclosure" in name: return "Information Disclosure"
    if "security header" in name: return "Security Header"
    if "configuration" in name: return "Security Configuration"
    if "crypto" in name: return "crypto"
    if "hash" in name: return "hash"
    if "ldap" in name: return "ldapi"
    if "xpath" in name: return "xpathi"
    if "trust" in name: return "trustbound"
    if "weak random" in name: return "weakrand"
    return "Other"

def alert_to_row(alert: dict) -> dict:
    alert_name = alert.get("alert") or alert.get("name") or alert.get("title") or "Unknown"
    existing_category = alert.get("category")
    cat = existing_category if existing_category else category_from_name(alert_name)
    return {
        "alert": alert_name,
        "url": get(alert, "url", "uri", "target"),
        "risk": normalize_risk(alert.get("risk") or alert.get("riskdesc") or alert.get("riskcode") or alert.get("severity")),
        "confidence": normalize_confidence(alert.get("confidence") or alert.get("conf")),
        "evidence": get(alert, "evidence"),
        "attack": get(alert, "attack", "payload"),
        "param": get(alert, "param", "parameter", "parameterName"),
        "method": (get(alert, "method") or "UNKNOWN").upper(),
        "cweid": alert.get("cweid") or alert.get("cwe") or alert.get("cweId") or "",
        "category": cat,
        "source_self_scan": 1,
        "source_owasp_benchmark": 0,
    }

def build_dataframe(alerts: list[dict]) -> pd.DataFrame:
    rows = [alert_to_row(a) for a in alerts if isinstance(a, dict)]
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    required = ["alert", "url", "risk", "confidence", "evidence", "attack", "param", "method", "cweid", "category", "source_self_scan", "source_owasp_benchmark"]
    for col in required:
        if col not in df.columns:
            df[col] = ""
    return df

def predict_scan(alerts: list[dict]) -> list[dict]:
    if MODEL is None:
        raise RuntimeError("ML model not loaded.")
    if not alerts:
        return []

    df = build_dataframe(alerts)
    X, processed_df = build_features(df, FEATURES)

    # ---- DEBUG: print first row of feature matrix ----
    print("\n================ MODEL INPUT ================\n")
    print(X.iloc[0].to_string())
    print("\n=============================================\n")

    probabilities = MODEL.predict_proba(X)[:, 1]
    predictions = MODEL.predict(X)

    results = []
    for i in range(len(processed_df)):
        row = processed_df.iloc[i]

        # --- Fix 1: proper numpy type conversion ---
        feature_vector = {}
        for feature in FEATURES:
            value = X.iloc[i][feature]
            if isinstance(value, np.integer):
                value = int(value)
            elif isinstance(value, np.floating):
                value = float(value)
            elif isinstance(value, np.bool_):
                value = bool(value)
            feature_vector[feature] = value

        # --- Ensure JSON serializable ---
        feature_vector = {
            k: (int(v) if isinstance(v, np.integer)
                else float(v) if isinstance(v, np.floating)
                else bool(v) if isinstance(v, np.bool_)
                else str(v) if isinstance(v, Path)
                else v)
            for k, v in feature_vector.items()
        }

        # --- Fix 2: convert predictions and probability properly ---
        pred = int(predictions[i].item() if hasattr(predictions[i], "item") else predictions[i])
        prob = float(round(float(probabilities[i]), 4))

        # --- Fix 3: convert pandas values to Python types ---
        results.append({
            "alert": str(row["alert"]),
            "risk": str(row["risk"]),
            "url": str(row["url"]),
            "parameter": str(row["param"]),
            "evidence": str(row["evidence"]),
            "confidence": str(row["confidence"]),
            "category": str(row["category"]),
            "prediction": pred,
            "probability": prob,
            "features": feature_vector,
            "final_verdict": "Verified" if pred == 1 else "Not Verified",
            "verification_logs": None,
        })

    logger.info("Predicted %d alerts.", len(results))
    return results

# ---------- Main API ----------
def analyze_scan(input_data):
    if MODEL is None:
        return {"status": "error", "predictions": [], "errors": ["ML model not loaded."]}

    errors = []
    data = None
    file_path = None

    if isinstance(input_data, Path):
        file_path = input_data
    elif isinstance(input_data, bytes):
        try:
            data = json.loads(input_data.decode("utf-8"))
        except Exception as exc:
            return {"status": "error", "predictions": [], "errors": [str(exc)]}
    elif isinstance(input_data, str):
        if os.path.exists(input_data):
            file_path = Path(input_data)
        else:
            try:
                data = json.loads(input_data)
            except Exception:
                return {"status": "error", "predictions": [], "errors": ["Invalid JSON."]}
    elif isinstance(input_data, (dict, list)):
        data = input_data
    else:
        return {"status": "error", "predictions": [], "errors": [f"Unsupported input type: {type(input_data)}"]}

    if file_path is not None:
        try:
            with open(file_path, "r", encoding="utf-8") as fp:
                data = json.load(fp)
        except Exception as exc:
            return {"status": "error", "predictions": [], "errors": [str(exc)]}

    alerts = []
    if isinstance(data, list):
        alerts = data
    elif isinstance(data, dict):
        if "site" in data:
            for site in data.get("site", []):
                alerts.extend(site.get("alerts", []))
        elif "alerts" in data:
            alerts = data["alerts"]
        else:
            for value in data.values():
                if isinstance(value, list) and len(value) and isinstance(value[0], dict):
                    if "alert" in value[0] or "name" in value[0]:
                        alerts = value
                        break

    if not alerts:
        return {"status": "success", "predictions": [], "errors": []}

    logger.info("Processing %d alerts.", len(alerts))

    try:
        predictions = predict_scan(alerts)
    except Exception as exc:
        logger.exception(exc)
        return {"status": "error", "predictions": [], "errors": [str(exc)]}

    return {"status": "success", "predictions": predictions, "errors": errors}

# ---------- Diagnostics ----------
def print_model_info():
    if MODEL is None:
        logger.error("No model loaded.")
        return
    logger.info("=" * 70)
    logger.info("MODEL INFORMATION")
    logger.info("=" * 70)
    logger.info("Model : %s", type(MODEL).__name__)
    logger.info("Features : %d", len(FEATURES))
    if DEBUG:
        logger.info("-" * 70)
        logger.info("Expected feature list")
        logger.info("-" * 70)
        for f in FEATURES:
            logger.info(f)
    logger.info("=" * 70)

def validate_model():
    if MODEL is None or not FEATURES:
        logger.error("Model validation failed.")
        return False
    logger.info("Model validation successful.")
    return True

if __name__ == "__main__":
    print_model_info()
    validate_model()
