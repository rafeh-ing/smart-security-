"""
Universal payload normalizer.
"""

import re


class PayloadNormalizer:

    @staticmethod
    def normalize(payload: str) -> str:

        if payload is None:
            return ""

        payload = payload.strip()

        payload = re.sub(
            r"\s+",
            " ",
            payload
        )

        return payload
