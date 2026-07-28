import logging

from payload_engine.pipeline.analyze_pipeline import AnalyzePipeline
from payload_engine.services.scan_service import ScanService

logger = logging.getLogger(__name__)


class LiveScanPipeline:
    """
    Execute a live scan and analyze the generated
    ZAP report.
    """

    @staticmethod
    def run(
        project_name: str,
        target_url: str,
    ) -> dict:

        logger.info(
            "Starting live scan for %s",
            target_url,
        )

        try:

            scan_file = ScanService.run_scan(
                project_name,
                target_url,
            )

            results = AnalyzePipeline.analyze(
                scan_file
            )

            logger.info(
                "Live scan completed successfully."
            )

            return results

        except Exception:

            logger.exception(
                "Live scan pipeline failed."
            )

            raise
