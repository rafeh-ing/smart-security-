import logging

logger = logging.getLogger(__name__)


CONFIDENCE_THRESHOLD = 0.80

VERIFIED = "Verified"
LIKELY_TRUE_POSITIVE = "Likely True Positive"
MANUAL_REVIEW = "Needs Manual Review"
FALSE_POSITIVE = "False Positive"


class VerificationService:
    """
    Assign a final verification verdict to analyzed alerts.
    """

    @staticmethod
    def verify(
        analysis: list[dict],
    ) -> list[dict]:
        """
        Verify analyzed alerts and assign a final verdict.

        Parameters
        ----------
        analysis : list[dict]
            Output of the analysis pipeline.

        Returns
        -------
        list[dict]
            Verified alerts.
        """

        logger.info(
            "Verifying %d alerts.",
            len(analysis),
        )

        verified = []

        for alert in analysis:

            item = dict(alert)

            try:
                prediction = int(item.get("prediction", 0))
            except (TypeError, ValueError):
                prediction = 0

            try:
                probability = float(item.get("probability", 0.0))
            except (TypeError, ValueError):
                probability = 0.0

            payloads = item.get("payloads", [])

            item["final_verdict"] = VerificationService._decide_verdict(
                prediction,
                probability,
                payloads,
            )

            verified.append(item)

        logger.info("Verification completed.")

        return verified

    @staticmethod
    def _decide_verdict(
        prediction: int,
        probability: float,
        payloads: list,
    ) -> str:

        if prediction == 1:
            return VERIFIED

        if probability >= CONFIDENCE_THRESHOLD:
            return LIKELY_TRUE_POSITIVE

        if payloads:
            return MANUAL_REVIEW

        return FALSE_POSITIVE
