import subprocess
import re

CONFIRMED_PATTERNS = [
    "sqlmap resumed the following injection point",
    "sqlmap identified the following injection point",
]
REJECTED_PATTERNS = [
    "all tested parameters do not appear to be injectable",
]


def verify_sql(url, param=None, cookie=None, timeout=120):
    cmd = ["python3", "/home/rafeh/tools/sqlmap/sqlmap.py", "-u", url,
           "--batch", "--level=1", "--risk=1", "--timeout=10", "--flush-session"]

    if param:
        cmd += ["-p", param]
    if cookie:
        cmd += ["--cookie", cookie]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        output = (result.stdout or "") + (result.stderr or "")
    except subprocess.TimeoutExpired:
        return {"status": "Unknown", "tool": "sqlmap", "reason": "timeout"}
    except FileNotFoundError:
        return {"status": "Unknown", "tool": "sqlmap", "reason": "sqlmap_not_installed"}

    lower_out = output.lower()

    if any(p in lower_out for p in CONFIRMED_PATTERNS):
        injection_type = _extract_injection_type(output)
        return {"status": "Confirmed", "tool": "sqlmap", "injection_type": injection_type}
    elif any(p in lower_out for p in REJECTED_PATTERNS):
        return {"status": "Rejected", "tool": "sqlmap"}
    else:
        return {"status": "Unknown", "tool": "sqlmap", "reason": "ambiguous_output"}


def _extract_injection_type(output):
    match = re.search(r"Type:\s*(.+)", output)
    return match.group(1).strip() if match else "unspecified"
