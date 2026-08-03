from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from payload_engine.api.analysis import analyze_scan
from payload_engine.api.inference import recommend
from payload_engine.api.scan_live import run_live_scan
from src.verifiers.verify_sql import verify_sql
from src.verifiers.verify_xss import verify_xss
import json
import uuid
import traceback
from pathlib import Path
import pandas as pd
from datetime import datetime

app = FastAPI(
    title="Smart Security Payload API",
    version="1.0"
)


class RecommendationRequest(BaseModel):
    query: str
    top_k: int = 5


class LiveScanRequest(BaseModel):
    project_name: str
    target_url: str


class VerifyRequest(BaseModel):
    alert: str
    url: str
    param: str = ""
    method: str = ""


# ------------------------------------------------------------------
# Helper: persist manual verification
# ------------------------------------------------------------------
def save_manual_verification(request: VerifyRequest, result: dict):
    runtime_dir = Path("processed/runtime")
    runtime_dir.mkdir(parents=True, exist_ok=True)
    csv_path = runtime_dir / "manual_verifications.csv"

    row = {
        "url": request.url,
        "alert": request.alert,
        "final_verdict": result["status"],
        "verification_logs": json.dumps(result.get("logs", {}))
    }

    if csv_path.exists():
        df = pd.read_csv(csv_path)
        mask = (df["url"] == request.url) & (df["alert"] == request.alert)
        if mask.any():
            df.loc[mask, "final_verdict"] = result["status"]
            df.loc[mask, "verification_logs"] = json.dumps(result.get("logs", {}))
        else:
            df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])
    df.to_csv(csv_path, index=False)


# ------------------------------------------------------------------
# REAL VERIFICATION DISPATCHER
# ------------------------------------------------------------------
def dispatch_verification(alert: str, url: str, param: str = None, cookie: str = None):
    alert_lower = alert.lower()
    logs = {}

    try:
        if "sql injection" in alert_lower or "sqli" in alert_lower:
            result = verify_sql(url, param=param, cookie=cookie)
            status = result.get("status", "Unknown")
            raw = result.get("raw_output") or f"Injection type: {result.get('injection_type', 'unknown')}"
            logs["sqlmap"] = raw

        elif "cross site scripting" in alert_lower or "xss" in alert_lower:
            result = verify_xss(url, param=param, cookie=cookie)
            status = result.get("status", "Unknown")
            raw = result.get("raw_output") or f"Payload: {result.get('payload', 'none')}"
            logs["xsstrike"] = raw

        else:
            status = "Manual Review Required"
            logs["reason"] = "no_verifier_implemented"
            logs["manual_review"] = "This alert type does not have an automated verifier."

    except Exception as e:
        status = "Unknown"
        logs["error"] = str(e)

    return {
        "status": status,
        "logs": logs
    }


# ------------------------------------------------------------------
# Helper: normalize analysis output
# ------------------------------------------------------------------
def normalize_analysis(analysis):
    if isinstance(analysis, list):
        return analysis
    elif isinstance(analysis, dict):
        possible_keys = ['predictions', 'alerts', 'results', 'data', 'findings']
        for key in possible_keys:
            if key in analysis and isinstance(analysis[key], list):
                return analysis[key]
        return [analysis]
    else:
        raise TypeError(f"Unexpected analysis type: {type(analysis)}")


# ------------------------------------------------------------------
# Helper: extract alerts from uploaded JSON
# ------------------------------------------------------------------
def extract_alerts_from_json(data):
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        return []
    if "site" in data:
        sites = data["site"]
        if isinstance(sites, list):
            alerts = []
            for site in sites:
                if isinstance(site, dict):
                    alerts.extend(site.get("alerts", []))
            return alerts
        elif isinstance(sites, dict):
            return sites.get("alerts", [])
    for key in ("alerts", "alerts_list", "findings", "vulnerabilities"):
        value = data.get(key)
        if isinstance(value, list):
            return value
        if isinstance(value, dict):
            nested = value.get("alerts")
            if isinstance(nested, list):
                return nested
    if "alert" in data:
        return [data]
    return []


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------

@app.get("/")
def root():
    return {"status": "running", "service": "Smart Security Payload API"}


@app.post("/recommend")
def recommend_endpoint(req: RecommendationRequest):
    return recommend(req.query, top_k=req.top_k)


@app.post("/scan/live")
def live_scan(req: LiveScanRequest):
    # 1. Run the actual scan (returns dict with "scan_json")
    result = run_live_scan(req.project_name, req.target_url)

    # 2. Analyse the scan results
    print(">>> BEFORE analyze_scan (live)")
    raw_analysis = analyze_scan(result["scan_json"])
    print(">>> AFTER analyze_scan (live)")

    analysis = normalize_analysis(raw_analysis)
    print(f"[DEBUG] Live scan: analysis has {len(analysis)} items")

    # 3. Save to runs/latest (same as upload)
    run_id = f"live_{uuid.uuid4().hex[:8]}"
    run_dir = Path("runs/latest")
    run_dir.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(analysis)

    print(">>> BEFORE to_json (live)")
    df.to_json(run_dir / "analysis.json", orient="records", indent=2)
    print(">>> AFTER to_json (live)")

    meta = {
        "run": run_id,
        "source": "live_scan",
        "project": req.project_name,
        "target": req.target_url,
        "alerts": len(df),
        "timestamp": datetime.now().isoformat()
    }
    with open(run_dir / "metadata.json", "w") as f:
        json.dump(meta, f, indent=2)

    risk_dist = df["risk"].value_counts().to_dict() if "risk" in df.columns else {}
    cat_dist = df["category"].value_counts().to_dict() if "category" in df.columns else {}
    report = {
        "total_alerts": len(df),
        "risk_distribution": risk_dist,
        "categories": cat_dist
    }
    with open(run_dir / "report.json", "w") as f:
        json.dump(report, f, indent=2)

    # 4. Return consistent keys: run, alerts, report
    return {
        "status": "completed",
        "run": run_id,
        "alerts": len(analysis),
        "report": report,
        "results": analysis[:25]
    }


@app.post("/scan/upload")
async def upload_scan(file: UploadFile = File(...)):
    try:
        content = await file.read()
        data = json.loads(content.decode("utf-8"))
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"File read error: {str(e)}")

    alerts = extract_alerts_from_json(data)
    if not alerts:
        if isinstance(data, dict):
            alerts = [data]
        else:
            alerts = []

    if not isinstance(alerts, list):
        raise HTTPException(status_code=400, detail="Alerts must be a list")

    print(f"[DEBUG] Upload: extracted {len(alerts)} alerts")

    try:
        print(">>> BEFORE analyze_scan (upload)")
        raw_analysis = analyze_scan(alerts)
        print(">>> AFTER analyze_scan (upload)")
    except Exception as e:
        print("ERROR in analyze_scan:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

    try:
        analysis = normalize_analysis(raw_analysis)
    except TypeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    print(f"[DEBUG] Upload: analysis has {len(analysis)} items")

    if not analysis:
        run_id = f"upload_{uuid.uuid4().hex[:8]}"
        run_dir = Path("runs/latest")
        run_dir.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame()
        print(">>> BEFORE to_json (upload empty)")
        df.to_json(run_dir / "analysis.json", orient="records", indent=2)
        print(">>> AFTER to_json (upload empty)")
        meta = {
            "run": run_id,
            "source": "uploaded_scan",
            "alerts": 0,
            "timestamp": datetime.now().isoformat()
        }
        with open(run_dir / "metadata.json", "w") as f:
            json.dump(meta, f, indent=2)
        return {
            "run": run_id,
            "alerts": 0,
            "source": "uploaded_scan",
            "report": {"total_alerts": 0, "risk_distribution": {}, "categories": {}},
            "results": []
        }

    run_id = f"upload_{uuid.uuid4().hex[:8]}"
    run_dir = Path("runs/latest")
    run_dir.mkdir(parents=True, exist_ok=True)

    try:
        df = pd.DataFrame(analysis)
    except Exception as e:
        print("ERROR creating DataFrame:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"DataFrame creation failed: {str(e)}")

    print(">>> BEFORE to_json (upload)")
    df.to_json(run_dir / "analysis.json", orient="records", indent=2)
    print(">>> AFTER to_json (upload)")

    meta = {
        "run": run_id,
        "source": "uploaded_scan",
        "alerts": len(df),
        "timestamp": datetime.now().isoformat()
    }
    with open(run_dir / "metadata.json", "w") as f:
        json.dump(meta, f, indent=2)

    risk_dist = df["risk"].value_counts().to_dict() if "risk" in df.columns else {}
    cat_dist = df["category"].value_counts().to_dict() if "category" in df.columns else {}
    report = {
        "total_alerts": len(df),
        "risk_distribution": risk_dist,
        "categories": cat_dist
    }
    with open(run_dir / "report.json", "w") as f:
        json.dump(report, f, indent=2)

    return {
        "run": run_id,
        "alerts": len(analysis),
        "source": "uploaded_scan",
        "report": report,
        "results": analysis[:25]
    }


@app.post("/verify/alert")
def verify_alert(request: VerifyRequest):
    try:
        result = dispatch_verification(
            alert=request.alert,
            url=request.url,
            param=request.param or "",
            cookie=None
        )
        save_manual_verification(request, result)
        return {
            "verdict": result["status"],
            "logs": result.get("logs", {})
        }
    except Exception as e:
        print("ERROR in verify_alert:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
