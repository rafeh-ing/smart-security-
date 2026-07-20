import subprocess
from pathlib import Path


def run_live_scan(project_name: str, target_url: str):

    subprocess.run(
        [
            "python",
            "src/run_scan_with_capture.py",
            project_name,
            target_url,
        ],
        check=True,
    )

    output = Path("raw/zap_reports") / project_name

    return {
        "scan_json": output / "scan.json",
        "captured_json": output / "captured.json",
    }
