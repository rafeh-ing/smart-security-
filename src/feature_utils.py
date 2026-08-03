import pandas as pd
import numpy as np

RISK_MAP = {"informational": 0, "info": 0, "low": 1, "medium": 2, "high": 3}
CONF_MAP = {"false positive": 0, "low": 1, "medium": 2, "high": 3, "confirmed": 3}

XSS_MARKERS = ["<script>", "alert(", "onerror=", "javascript:", "<img", "svg/onload"]


def normalize_risk(value):
    s = str(value).strip().lower()
    if s in RISK_MAP:
        return RISK_MAP[s]
    try:
        return int(float(s))
    except ValueError:
        return None


def normalize_confidence(value):
    s = str(value).strip().lower()
    if s in CONF_MAP:
        return CONF_MAP[s]
    try:
        return int(float(s))
    except ValueError:
        return None


def infer_param_location(row):
    param = str(row.get("param", "")).strip()
    if not param:
        return "none"
    url = str(row.get("url", ""))
    if "?" in url and param.lower() in url.split("?", 1)[1].lower():
        return "query"
    return "body_or_header"


def build_features(df, feature_list):
    df = df.copy()

    df["risk_score"] = df["risk"].apply(normalize_risk).fillna(0).astype(int)
    df["confidence_score"] = df["confidence"].apply(normalize_confidence).fillna(0).astype(int)

    df["evidence"] = df.get("evidence", "").fillna("")
    df["evidence_length"] = df["evidence"].str.len()
    df["has_evidence"] = (df["evidence_length"] > 0).astype(int)

    df["attack"] = df.get("attack", "").fillna("")
    df["payload_reflected"] = df.apply(
        lambda r: int(bool(r["attack"]) and r["attack"] in r["evidence"]), axis=1
    )
    df["has_xss_marker"] = df["evidence"].apply(
        lambda e: int(any(m in str(e).lower() for m in XSS_MARKERS))
    )

    df["param_location"] = df.apply(infer_param_location, axis=1)
    df["cweid"] = df.get("cweid", "")
    df["has_cwe"] = df["cweid"].apply(lambda c: int(str(c).strip() not in ("", "-1", "nan")))

    df["alerts_on_endpoint"] = df.groupby("url")["url"].transform("count")
    df["distinct_params_on_endpoint"] = df.groupby("url")["param"].transform("nunique")

    method_dummies = pd.get_dummies(
        df.get("method", "UNKNOWN").fillna("UNKNOWN"),
        prefix="method"
    )

    loc_dummies = pd.get_dummies(
        df["param_location"],
        prefix="param_loc"
    )

    category_dummies = pd.get_dummies(
        df.get("category", "Other").fillna("Other"),
        prefix="cat"
    )

    X = pd.concat(
        [
            df,
            method_dummies,
            loc_dummies,
            category_dummies
        ],
        axis=1
    )

    for col in feature_list:
        if col not in X.columns:
            X[col] = 0
    X_clean = X[feature_list].fillna(0)

    # =========================================================
    # FOCUSED DEBUG – check specific category dummy columns
    # =========================================================
    print("\n========== FEATURE CHECK ==========\n")
    print(df[["alert", "category"]].head())
    print()
    print(
        X[
            [
                "cat_cmdi",
                "cat_pathtraver",
                "cat_securecookie",
                "cat_sqli",
                "cat_xss",
            ]
        ].head()
    )
    print("\n===================================\n")
    # =========================================================

    return X_clean, df
