import logging
from collections import Counter

logger = logging.getLogger(__name__)


class ReportService:
    """
    Generate summary statistics from analyzed alerts.
    """

    @staticmethod
    def generate(
        alerts: list[dict],
    ) -> dict:
        """
        Generate a report summarizing analyzed alerts.

        Parameters
        ----------
        alerts : list[dict]
            List of analyzed or verified alerts.

        Returns
        -------
        dict
            Summary report.
        """

        logger.info(
            "Generating report for %d alerts.",
            len(alerts),
        )

        report = {
            "total_alerts": len(alerts),
            "categories": ReportService._count(alerts, "category"),
            "risk_distribution": ReportService._count(alerts, "risk"),
        }

        logger.info("Report generated successfully.")

        return report

    @staticmethod
    def _count(
        alerts: list[dict],
        field: str,
    ) -> dict:

        counter = Counter()

        for alert in alerts:
            counter[alert.get(field, "Unknown")] += 1

        return dict(counter)
