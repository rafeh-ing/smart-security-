import logging

from payload_engine.api.inference import recommend


logger = logging.getLogger(__name__)


class PayloadService:
    """
    Provides AI-powered payload recommendations
    using semantic similarity search and
    attack-family prediction.
    """

    @staticmethod
    def recommend(
        query: str,
        top_k: int = 5,
    ) -> list[dict]:
        """
        Recommend the most relevant payloads.

        Parameters
        ----------
        query : str
            User query or vulnerability description.

        top_k : int
            Number of payloads to return.

        Returns
        -------
        list[dict]
            Ranked payload recommendations.
        """

        query = query.strip()

        if not query:
            raise ValueError("Query cannot be empty.")

        if top_k < 1:
            raise ValueError("top_k must be positive.")

        top_k = min(top_k, 50)

        logger.info("Generating payload recommendations.")

        try:
            results = recommend(
                query=query,
                top_k=top_k,
            )

            logger.info(
                "Returned %d payloads.",
                len(results),
            )

            return results

        except Exception as exc:

            logger.exception(
                "Payload recommendation failed."
            )

            raise RuntimeError(
                "Unable to generate payload recommendations."
            ) from exc
