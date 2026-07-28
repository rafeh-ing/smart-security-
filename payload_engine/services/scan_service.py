import logging
import re
import subprocess
import sys
from pathlib import Path


logger = logging.getLogger(__name__)


class ScanService:
    """
    Execute an OWASP ZAP live scan and return
    the generated scan report.
    """

    @staticmethod
    def run_scan(
        project_name: str,
        target_url: str,
    ) -> Path:
        """
        Run a live OWASP ZAP scan.

        Parameters
        ----------
        project_name : str
            Name of the scan project.

        target_url : str
            Target URL to scan.

        Returns
        -------
        Path
            Path to the generated scan.json file.
        """

        if not re.fullmatch(r"[A-Za-z0-9_-]+", project_name):
            raise ValueError("Invalid project name.")

        logger.info(
            "Starting scan for project '%s'.",
            project_name,
        )

        try:
            subprocess.run(
                [
                    sys.executable,
                    "src/run_scan_with_capture.py",
                    project_name,
                    target_url,
                ],
                check=True,
            )
        except subprocess.CalledProcessError as exc:
            logger.exception("Live scan failed.")
            raise RuntimeError("Live scan failed.") from exc

        scan_file = (
            Path("raw")
            / "zap_reports"
            / project_name
            / "scan.json"
        )

        if not scan_file.exists():
            raise FileNotFoundError(
                f"Scan output not found: {scan_file}"
            )

        logger.info(
            "Scan completed successfully."
        )

        return scan_file
