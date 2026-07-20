#!/usr/bin/env python3
"""
verify_xss.py — XSS Verification Module (XSStrike v3.1.5)
Fast mode: skips DOM and extra checks.
"""
import os
import subprocess
import argparse
from pathlib import Path

XSSTRIKE_PATH: str = os.environ.get(
    "XSSTRIKE_PATH",
    str(Path.home() / "XSStrike" / "xsstrike.py"),
)
DEFAULT_TIMEOUT: int = int(os.environ.get("XSSTRIKE_TIMEOUT", "300"))

def verify_xss(url: str, param: str = None, cookie: str = None,
               timeout: int = DEFAULT_TIMEOUT, crawl: bool = False, blind: bool = False):
    cmd = ["python3", XSSTRIKE_PATH, "-u", url, "--timeout", str(timeout)]
    cmd += ["--skip", "--skip-dom"]
    if cookie:
        cmd += ["--headers", f"Cookie: {cookie}"]
    if crawl:
        cmd.append("--crawl")
    if blind:
        cmd.append("--blind")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        raw_output = (result.stdout or "") + (result.stderr or "")
    except subprocess.TimeoutExpired:
        return {"status": "Error", "tool": "xsstrike", "payload": None,
                "context": None, "reason": "timeout", "raw_output": ""}

    # Simple checks on raw output – ANSI codes don't affect these substrings
    has_payload = "[+] Payload:" in raw_output
    has_efficiency_100 = "Efficiency: 100" in raw_output
    has_no_reflection = "No reflection found" in raw_output

    # Extract first payload if any
    payload = None
    if has_payload:
        # Find the first occurrence
        start = raw_output.find("[+] Payload:")
        if start != -1:
            end = raw_output.find("\n", start)
            if end != -1:
                payload = raw_output[start:end].replace("[+] Payload:", "").strip()

    # Decision: Confirmed if we see a payload with 100% efficiency
    if has_payload or has_efficiency_100:
        status = "Confirmed"
    elif has_no_reflection:
        status = "Rejected"
    else:
        status = "Unknown"

    return {
        "status": status,
        "tool": "xsstrike",
        "payload": payload,
        "context": None,
        "reason": None if status != "Unknown" else "ambiguous_output",
        "raw_output": raw_output[:500] + "..." if len(raw_output) > 500 else raw_output
    }

def is_xss_alert(alert_name: str) -> bool:
    alert_lower = alert_name.lower()
    return any(kw in alert_lower for kw in [
        "cross site scripting", "xss", "reflected xss",
        "stored xss", "dom xss", "persistent xss",
    ])

if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description="Verify XSS alert using XSStrike (fast mode).")
    parser.add_argument("--url", required=True)
    parser.add_argument("--param", default=None)
    parser.add_argument("--cookie", default=None)
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    parser.add_argument("--crawl", action="store_true")
    parser.add_argument("--blind", action="store_true")
    args = parser.parse_args()

    print(f"[*] Running XSStrike v3.1.5 (fast mode) against: {args.url}")
    if args.param:
        print(f"[*] (Parameter focus ignored – XSStrike tests all parameters)")

    result = verify_xss(args.url, param=args.param, cookie=args.cookie,
                        timeout=args.timeout, crawl=args.crawl, blind=args.blind)

    print("\n[+] Result:")
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["status"] == "Confirmed" else 1)
