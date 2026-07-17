"""
Base Enricher

Every enricher receives one payload record,
adds information,
and returns the updated record.
"""


class BaseEnricher:

    NAME = "base"

    def enrich(self, record: dict) -> dict:
        return record
