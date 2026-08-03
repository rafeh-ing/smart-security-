# api.py
import sys
import os
import subprocess
import json
import re
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

# Add src/ to path so we can import verifiers
ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

# Import your verification functions
from verifiers.verify_sql import verify_sql
from verifiers.verify_xss import verify_xss

app = FastAPI(
    title="Security Platform API",
    description="Active scanning and verification dispatcher",
    version="1.0.0"
)

# ------------------------------------------------------------
# Pydantic models
# ------------------------------------------------------------
class ScanRequest(BaseModel):
    project_name: str
    target_url: str

class ScanResponse(BaseModel):
    run: str
    alerts: int

class VerifyRequest(BaseModel):
    alert: str
    url: str
    param: str = None
    method: str = None
    cookie: str = None

class VerifyResponse(BaseModel):
    verdict: str   # "Confirmed", "Rejected", "Manual Review Required", "Unknown"
    logs: dict     # tool name -> raw output string

# ------------------------------------------------------------
# Helper: get DVWA session cookie (if needed)
# ------------------------------------------------------------
def get_dvwa_cookie():
    """Refresh a valid authenticated session for DVWA."""
    cookie_file = "/tmp/dvwa_cookies.txt"
    subprocess.run(["rm", "-f", cookie_file], capture_output=True)
    subprocess.run([
        "curl", "-s", "-c", cookie_file, "-b", cookie_file,
        "http://127.0.0.1:8081/login.php", "-o", "/tmp/login_page.html"
    ], capture_output=True)

    with open("/tmp/login_page.html") as f:
        html = f.read()
    match = re.search(r"user_token' value='([a-f0-9]{32})", html)
    if not match:
        raise RuntimeError("Failed to extract CSRF token")
    token = match.group(1)

    subprocess.run([
        "curl", "-s", "-L", "-c", cookie_file, "-b", cookie_file,
        "-d", f"username=admin&password=password&user_token={token}&Login=Login",
        "http://127.0.0.1:8081/login.php", "-o", "/tmp/after_login.html"
    ], capture_output=True)

    subprocess.run([
        "curl", "-s", "-c", cookie_file, "-b", cookie_file,
        "-d", "security=low&seclev_submit=Submit",
        "http://127.0.0.1:8081/security.php", "-o", "/tmp/security_set.html"
    ], capture_output=True)

    with open(cookie_file) as f:
        content = f.read()
    sess_match = re.search(r"PHPSESSID\t(\w+)", content)
    if not sess_match:
        raise RuntimeError("PHPSESSID not found")
    phpsessid = sess_match.group(1)
    return f"PHPSESSID={phpsessid}; security=low"

# ------------------------------------------------------------
# Verification dispatcher
# ------------------------------------------------------------
def dispatch_verification(alert: str, url: str, param: str = None, cookie: str = None):
    """
    Dispatch to the appropriate verifier based on alert name.
    Returns a dict with 'status' (string) and 'logs' (dict).
    """
    alert_lower = alert.lower()
    logs = {}

    try:
        if "sql injection" in alert_lower or "sqli" in alert_lower:
            result = verify_sql(url, param=param, cookie=cookie)
            status = result.get("status", "Unknown")
            # Extract raw_output if present; otherwise provide a summary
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

    return {"status": status, "logs": logs}

# ------------------------------------------------------------
# API Endpoints
# ------------------------------------------------------------
@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/scan/live", response_model=ScanResponse)
async def scan_live(request: ScanRequest):
    """
    Run an active ZAP scan.
    Calls run_scan.py with the given project name and target URL.
    """
    try:
        # Build command – adjust path to run_scan.py if needed
        script_path = ROOT / "src" / "run_scan.py"   # or wherever it is
        if not script_path.exists():
            # Try alternative location
            script_path = ROOT / "run_scan.py"
        if not script_path.exists():
            raise HTTPException(status_code=500, detail="run_scan.py not found")

        cmd = ["python3", str(script_path), request.project_name, request.target_url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if result.returncode != 0:
            raise HTTPException(status_code=500, detail=f"Scan failed: {result.stderr}")

        # Parse the output to extract the run ID and alert count
        # The script prints "Saved N alerts" and the output file path.
        # We can derive run from the project_name.
        output_file = ROOT / f"raw/zap_reports/{request.project_name}/scan.json"
        if not output_file.exists():
            # fallback: try to read the last line of stdout
            lines = result.stdout.strip().splitlines()
            if lines:
                last = lines[-1]
                if "Saved" in last:
                    import re
                    match = re.search(r"Saved (\d+) alerts", last)
                    alert_count = int(match.group(1)) if match else 0
                else:
                    alert_count = 0
            else:
                alert_count = 0
        else:
            with open(output_file) as f:
                data = json.load(f)
                alert_count = len(data) if isinstance(data, list) else 0

        return ScanResponse(run=request.project_name, alerts=alert_count)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Scan timed out")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/verify/alert", response_model=VerifyResponse)
async def verify_alert(request: VerifyRequest):
    """
    Verify a single alert using sqlmap or xsstrike.
    """
    try:
        # Get cookie if not provided
        cookie = request.cookie
        if cookie is None:
            # Try to get a fresh DVWA session
            try:
                cookie = get_dvwa_cookie()
            except Exception as e:
                # If we can't get a cookie, proceed without it
                cookie = None

        result = dispatch_verification(
            alert=request.alert,
            url=request.url,
            param=request.param,
            cookie=cookie
        )
        # Map status to UI verdicts
        status_map = {
            "Confirmed": "Confirmed",
            "Rejected": "Rejected",
            "Manual Review Required": "Manual Review Required",
            "Unknown": "Unknown",
        }
        verdict = status_map.get(result["status"], result["status"])
        return VerifyResponse(verdict=verdict, logs=result["logs"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ------------------------------------------------------------
# Run the server
# ------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
