"""
run_scan_with_capture.py

Re-scans a target application via ZAP, exactly like run_scan.py, but
ALSO captures the raw request/response message for every alert found
(via zapv2.core.message, per F1.3 of the cahier des charges), plus a
baseline (no-payload) request per endpoint for delta calculations, plus
XSS reflection context analysis (F2.7) for XSS-type alerts specifically.

Why this is a separate script rather than a patch to run_scan.py:
run_scan.py's job is "get alerts, save them" -- a 2-phase scan. This
script's job additionally requires capturing message history WHILE the
ZAP session for this app is still live, since that history does not
survive a session change (confirmed: it was already lost once before
this script was written). Keeping them separate avoids breaking the
simpler script's existing behavior for any case where capture isn't
needed.

Usage:
    python run_scan_with_capture.py <name> <url>

Output:
    raw/zap_reports/<name>/scan.json          -- same as run_scan.py
    raw/zap_reports/<name>/captured.json      -- one row per alert with
                                                  request/response pairs,
                                                  baseline comparison, and
                                                  derived evidence features
"""

from zapv2 import ZAPv2
import time
import json
import os
import sys
import re
from xss_context import analyze_xss_context, make_marker_payload

API_KEY = "smart-security-key"

if len(sys.argv) < 3:
    print("Usage: python run_scan_with_capture.py <name> <url>")
    exit()

NAME = sys.argv[1]
TARGET = sys.argv[2]
OUTPUT_DIR = f"raw/zap_reports/{NAME}"
SCAN_OUTPUT = f"{OUTPUT_DIR}/scan.json"
CAPTURE_OUTPUT = f"{OUTPUT_DIR}/captured.json"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---- ZAP initialization ----
ZAP_HOST = os.getenv("ZAP_HOST", "zap")
ZAP_PORT = os.getenv("ZAP_PORT", "8080")

zap = ZAPv2(
    apikey=API_KEY,
    proxies={
        "http": f"http://{ZAP_HOST}:{ZAP_PORT}",
        "https": f"http://{ZAP_HOST}:{ZAP_PORT}",
    },
)
# ---------------------------------------

print("[+] Target:", TARGET)

# ---- Phase 1: Spider ----
print("[+] Spider")
sid = zap.spider.scan(TARGET)
while int(zap.spider.status(sid)) < 100:
    print("Spider:", zap.spider.status(sid))
    time.sleep(5)

# ---- Phase 2: Active scan ----
print("[+] Active scan")

# Disable the DOM XSS scanner (plugin 40026), which is crashing ZAP
try:
    zap.ascan.disable_scanners("40026")
    print("[+] Disabled DOM XSS scanner (40026)")
except Exception as e:
    print("[!] Could not disable scanner:", e)

sid = zap.ascan.scan(TARGET)

print("Active Scan ID:", sid)

if not str(sid).isdigit():
    raise RuntimeError(f"ZAP refused active scan: {sid}")

# === MODIFIED LOOP ===
while True:
    status = zap.ascan.status(sid)
    print("Active:", status)

    if int(status) >= 100:
        break

    time.sleep(2)

print("[+] Active scan finished")
# =======================

# === ADDED DEBUGGING ===
print("[+] Fetching alerts")
alerts = zap.core.alerts()
print("Alerts:", len(alerts))
# =======================

# ---- Save the standard alert export ----
# === MODIFIED SAVE BLOCK ===
print("Saving scan...")

with open(SCAN_OUTPUT, "w") as f:
    json.dump(alerts, f, indent=4)

print("[+] Saved", len(alerts), "alerts")
# ===========================

# ---- Phase 3: Capture request/response + derive evidence features ----
print("[+] Capturing request/response pairs and deriving evidence features")

baseline_cache = {}


def endpoint_key(url, method):
    path = url.split("?")[0]
    return (path, method)


def get_or_fetch_baseline(zap_client, url, method):
    key = endpoint_key(url, method)

    if key in baseline_cache:
        return baseline_cache[key]

    try:

        result = zap_client.core.send_request(
            request=f"{method} {key[0]} HTTP/1.1\r\nHost: localhost\r\n\r\n",
            followredirects=True,
        )

        # Sometimes ZAP returns a list
        if isinstance(result, list):
            result = result[0] if result else None

        # Sometimes it returns a string (error)
        if isinstance(result, str):
            result = None

        # Sometimes it returns something unexpected
        if not isinstance(result, dict):
            result = None

        baseline_cache[key] = result
        return result

    except Exception:

        baseline_cache[key] = None
        return None
captured_rows = []
skipped_no_message = 0

for alert_summary in alerts:
    message_id = alert_summary.get("messageId")

    if message_id is None:
        skipped_no_message += 1
        captured_rows.append({**alert_summary, "capture_status": "no_message_id"})
        continue

    try:
        message = zap.core.message(message_id)
        # Defensive: views normally return the dict directly (unlike the
        # one-element-list-wrapped actions, e.g. send_request above), but
        # unwrap defensively here too rather than assume this holds for
        # every ZAP version.
        if isinstance(message, list):
            message = message[0] if message else {}
    except Exception as e:
        skipped_no_message += 1
        captured_rows.append({**alert_summary, "capture_status": f"message_fetch_failed: {e}"})
        continue

    request_header = message.get("requestHeader", "")
    request_body = message.get("requestBody", "")
    response_header = message.get("responseHeader", "")
    response_body = message.get("responseBody", "")
    rtt = message.get("rtt")

    url = alert_summary.get("url", "")
    method = alert_summary.get("method", "GET")

    baseline = get_or_fetch_baseline(zap, url, method)

    evidence_str = str(alert_summary.get("evidence", ""))
    payload_reflected_raw = bool(evidence_str) and evidence_str in response_body

    encoded_variants = [
        evidence_str.replace("<", "&lt;").replace(">", "&gt;"),
        evidence_str.replace('"', "&quot;"),
    ]
    payload_reflected_encoded = (
        not payload_reflected_raw
        and any(v in response_body for v in encoded_variants if v)
    )

    error_signatures = [
        "sql syntax", "mysql_fetch", "ora-0", "odbc", "sqlite_",
        "stack trace", "internal server error", "traceback (most recent",
        "warning: ", "fatal error",
    ]
    error_signature_present = any(sig in response_body.lower() for sig in error_signatures)

    response_status_delta = None
    response_length_delta = None
    response_time_delta = None

    if baseline and baseline.get("responseHeader"):
        try:
            baseline_status = int(re.search(r"\s(\d{3})\s", baseline["responseHeader"]).group(1))
            this_status = int(re.search(r"\s(\d{3})\s", response_header).group(1))
            response_status_delta = this_status - baseline_status
        except Exception:
            response_status_delta = None

        baseline_len = len(baseline.get("responseBody", ""))
        this_len = len(response_body)
        response_length_delta = this_len - baseline_len

        try:
            baseline_rtt = baseline.get("rtt")
            if baseline_rtt is not None and rtt is not None:
                response_time_delta = int(rtt) - int(baseline_rtt)
        except Exception:
            response_time_delta = None

    xss_context_result = None
    alert_name_lower = str(alert_summary.get("alert", "")).lower()
    is_xss_alert = any(k in alert_name_lower for k in ["xss", "cross site scripting"])

    if is_xss_alert and evidence_str:
        # The evidence string captured by ZAP is the raw payload itself
        # (e.g. "<script>alert(1)</script>"), which BeautifulSoup will
        # parse as real tags rather than literal text if searched for
        # directly as a string -- confirmed by testing against a
        # realistic XSS alert before this was caught (it silently
        # returned "unknown" instead of detecting the executable
        # <script> context). Since the evidence string itself contains
        # the very delimiters step 1 needs to check, run step 1 (survival
        # check) against the raw response text using the evidence string
        # directly, but run step 2 (DOM context) by searching the parsed
        # tree for the INNERMOST alphanumeric fragment of the evidence
        # (e.g. "alert" out of "<script>alert(1)</script>"), which DOES
        # survive as plain text inside whatever tag the payload landed
        # in, whether that tag is real (script executed) or literal
        # text (script escaped).
        # Strip real HTML tags from the evidence (so tag NAMES like
        # "script" don't leak into the search fragment -- a tag name is
        # never itself a text node, so including it would make the
        # fragment unfindable in the parsed tree even when the payload
        # executed correctly). Crucially, do NOT also strip punctuation
        # from what remains: the actual text node BeautifulSoup parses
        # out (e.g. "alert(1)") keeps its punctuation, so an
        # over-aggressive alphanumeric-only strip (producing "alert1")
        # would no longer be a substring of "alert(1)" and would fail to
        # match -- this exact failure was caught by testing before this
        # fix, so this step is intentionally limited to tag removal only.
        inner_fragment = re.sub(r"<[^>]+>", "", evidence_str).strip()

        if not inner_fragment:
            # The evidence is entirely tag syntax with no surviving text
            # content once tags are stripped -- this happens for
            # event-handler-based payloads like
            # "<img src=x onerror=alert(1)>", where the entire payload
            # IS the tag (no inner text to search for). This method's
            # text-node-based approach cannot classify this case: there
            # is no text fragment left to locate in the parsed tree.
            # Documented limitation, consistent with the cahier des
            # charges' own caveat about malformed/edge-case HTML --
            # event-handler XSS would need direct tag/attribute
            # inspection rather than text-node search, which is a
            # different method not implemented here.
            xss_context_result = {
                "reflected": evidence_str in response_body,
                "special_chars_survived": None,
                "dom_context": "event_handler_unclassified",
                "executable": None,
            }
        else:
            xss_context_result = analyze_xss_context(
                response_body, evidence_str, inner_text_marker=inner_fragment
            )

    captured_rows.append({
        **alert_summary,
        "capture_status": "ok",
        "request_header": request_header,
        "request_body": request_body,
        "response_header": response_header,
        "response_body_length": len(response_body),
        "rtt": rtt,
        "payload_reflected_raw": payload_reflected_raw,
        "payload_reflected_encoded": payload_reflected_encoded,
        "error_signature_present": error_signature_present,
        "response_status_delta": response_status_delta,
        "response_length_delta": response_length_delta,
        "response_time_delta": response_time_delta,
        "xss_reflected": xss_context_result["reflected"] if xss_context_result else None,
        "xss_special_chars_survived": xss_context_result["special_chars_survived"] if xss_context_result else None,
        "xss_dom_context": xss_context_result["dom_context"] if xss_context_result else None,
        "xss_executable": xss_context_result["executable"] if xss_context_result else None,
    })

with open(CAPTURE_OUTPUT, "w") as f:
    json.dump(captured_rows, f, indent=2)

print(f"[+] Captured {len(captured_rows)} rows ({skipped_no_message} without retrievable message)")
print("[+] Saved", CAPTURE_OUTPUT)
