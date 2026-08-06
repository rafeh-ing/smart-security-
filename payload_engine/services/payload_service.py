import logging
import os

import requests

logger = logging.getLogger(__name__)

API_URL = os.getenv("API_URL", "http://localhost:8000")


class PayloadService:
    """
    Provides AI-powered payload recommendations
    by calling the API service instead of importing
    the inference engine directly.
    """

    @staticmethod
    def recommend(
        query: str,
        top_k: int = 5,
    ) -> list[dict]:

        query = query.strip()

        if not query:
            raise ValueError("Query cannot be empty.")

        if top_k < 1:
            raise ValueError("top_k must be positive.")

        top_k = min(top_k, 50)

        logger.info("Requesting payload recommendations from API.")

        try:
            response = requests.post(
                f"{API_URL}/recommend",
                json={
                    "query": query,
                    "top_k": top_k,
                },
                timeout=120,
            )

            response.raise_for_status()

            results = response.json()

            logger.info(
                "Returned %d payloads.",
                len(results),
            )

            return results

        except requests.RequestException as exc:

            logger.exception(
                "Payload recommendation failed."
            )

            raise RuntimeError(
                "Unable to contact the recommendation API."
            ) from exc
