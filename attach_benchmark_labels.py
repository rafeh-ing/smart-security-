"""
attach_benchmark_labels.py

Joins a ZAP scan of OWASP Benchmark (raw/zap_reports/<name>/scan.json) against
the official expectedresults CSV to produce GROUND-TRUTH labels -- no rule,
no guessing. This is the highest-confidence label source in the whole
pipeline: every row's TP/FP status comes from OWASP's own test suite design,
not from anything ZAP reported about itself.

How the join works:
  - Every Benchmark test case is served under the app's /benchmark/ path,
    with each test class name (e.g. BenchmarkTest00001) appearing
    somewhere in its endpoint URL -- confirmed from OWASP's own ZAP
    scanning guide, which has you spider/scan the 'benchmark' folder.
    The exact sub-path layout isn't pinned down here since it depends on
    the deployed version; the regex below matches the test name as a
    substring anywhere in the URL, which is robust to that uncertainty.
  - The expectedresults CSV keys on "BenchmarkTestNNNNN" (the test name).
  - The join key is extracted with a regex rather than needing an exact
    URL match (ZAP often appends query params, fragments, or trailing
    slashes that would break a literal equality join).

Usage:
    python attach_benchmark_labels.py \\
        raw/zap_reports/benchmark/scan.json \\
        expectedresults.csv \\
        processed/normalized/benchmark_labeled.json

If expectedresults.csv isn't present yet, fetch it with:
    curl -o expectedresults.csv \\
      https://raw.githubusercontent.com/OWASP-Benchmark/BenchmarkJava/master/expectedresults-1.2.csv
"""

import csv
import json
import re
import sys
from pathlib import Path


TEST_NAME_PATTERN = re.compile(r"(BenchmarkTest\d+)", re.IGNORECASE)


def load_expected_results(csv_path):
    """Parse the OWASP Benchmark expectedresults CSV.

    Format (header is a comment line starting with '#'):
        # test name, category, real vulnerability, cwe, ...
        BenchmarkTest00001,pathtraver,true,22
    Note: `real vulnerability` is lowercase true/false in the actual file
    (verified against the live v1.2 CSV), and `category` uses compact
    codes, not full words -- e.g. "pathtraver" (not "path traversal"),
    "cmdi" (command injection), "sqli" (SQL injection), "xss",
    "crypto" (weak encryption), "hash" (weak hash), "weakrand" (weak PRNG),
    "trustbound" (trust boundary violation), "ldapi" (LDAP injection),
    "xpathi" (XPath injection), "securecookie" (insecure cookie flag).
    These do NOT line up 1:1 with this project's `category` column
    (03_label_analysis's get_category uses full words) -- treat
    benchmark_category as a separate field, don't merge it into `category`
    without an explicit mapping if you need cross-dataset category analysis.

    Returns: dict mapping test name -> {"category": str, "label": int, "cwe": str}
    """
    expected = {}
    with open(csv_path, newline="") as f:
        for row in csv.reader(f):
            if not row or row[0].strip().startswith("#"):
                continue
            if len(row) < 4:
                continue
            test_name, category, real_vuln, cwe = (
                row[0].strip(),
                row[1].strip(),
                row[2].strip(),
                row[3].strip(),
            )
            expected[test_name] = {
                "category": category,
                "label": 1 if real_vuln.upper() == "TRUE" else 0,
                "cwe": cwe,
            }
    return expected


def extract_test_name(url):
    """Pull 'BenchmarkTestNNNNN' out of a ZAP alert's url field, or None."""
    if not url:
        return None
    match = TEST_NAME_PATTERN.search(url)
    return match.group(1) if match else None


def attach_labels(scan_alerts, expected_results):
    """Attach ground-truth label/category/cwe to each alert that matches a
    known Benchmark test case. Alerts that don't match any test name
    (e.g. generic header checks ZAP raises against the app shell rather
    than a specific test page) are passed through with label=-1 and a
    note, NOT dropped -- they may still be useful for the same
    absence-based categories already handled in 03_label_analysis.
    """
    labeled = []
    unmatched = 0

    for alert in scan_alerts:
        url = alert.get("url", "")
        test_name = extract_test_name(url)

        if test_name and test_name in expected_results:
            gt = expected_results[test_name]
            alert = dict(alert)  # don't mutate the original
            alert["benchmark_test_name"] = test_name
            alert["benchmark_category"] = gt["category"]
            alert["benchmark_cwe"] = gt["cwe"]
            alert["label"] = gt["label"]
            alert["label_source"] = "owasp_benchmark_ground_truth"
        else:
            alert = dict(alert)
            alert["benchmark_test_name"] = test_name  # may be None
            alert["benchmark_category"] = None
            alert["benchmark_cwe"] = None
            alert["label"] = -1
            alert["label_source"] = "unmatched_no_ground_truth"
            unmatched += 1

        labeled.append(alert)

    return labeled, unmatched


def main():
    if len(sys.argv) < 4:
        print(
            "Usage: python attach_benchmark_labels.py "
            "<scan.json> <expectedresults.csv> <output.json>"
        )
        sys.exit(1)

    scan_path, csv_path, output_path = sys.argv[1], sys.argv[2], sys.argv[3]

    with open(scan_path) as f:
        scan_alerts = json.load(f)

    expected_results = load_expected_results(csv_path)
    print(f"[+] Loaded {len(expected_results)} ground-truth test cases from {csv_path}")
    print(f"[+] Loaded {len(scan_alerts)} alerts from {scan_path}")

    labeled, unmatched = attach_labels(scan_alerts, expected_results)

    n_tp = sum(1 for a in labeled if a["label"] == 1)
    n_fp = sum(1 for a in labeled if a["label"] == 0)
    n_unresolved = sum(1 for a in labeled if a["label"] == -1)

    print(f"[+] Labeled: TP={n_tp}  FP={n_fp}  unresolved={n_unresolved}")
    print(f"[+] {unmatched} alerts had no matching Benchmark test name "
          f"(generic/shell-level findings, not test-case-specific)")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(labeled, f, indent=2)

    print(f"[+] Wrote {output_path}")


if __name__ == "__main__":
    main()
