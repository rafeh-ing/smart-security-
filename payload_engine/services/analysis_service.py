import logging
from pathlib import Path

from payload_engine.api.analysis import analyze_scan


logger = logging.getLogger(__name__)


class AnalysisService:
    """
    Executes the vulnerability analysis engine on a ZAP scan.
    """

    @staticmethod
    def analyze(
        scan_file: str | Path,
    ) -> list[dict]:
        """
        Analyze a ZAP scan and return structured vulnerability data.

        Parameters
        ----------
        scan_file : str | Path
            Path to the ZAP scan report.

        Returns
        -------
        list[dict]
            List of analyzed alerts.
        """

        logger.info("Starting vulnerability analysis.")

        try:
            analysis = analyze_scan(scan_file)

            logger.info(
                "Analysis completed successfully."
            )

            return analysis

        except Exception as exc:

            logger.exception(
                "Analysis failed."
            )

            raise RuntimeError(
                "Unable to analyze scan."
            ) from exc
