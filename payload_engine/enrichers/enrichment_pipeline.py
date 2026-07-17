"""
Payload Enrichment Pipeline

Runs all enrichers sequentially.
"""

from .category_enricher import CategoryEnricher
from .dbms_enricher import DBMSEnricher


class EnrichmentPipeline:

    def __init__(self):

        self.enrichers = [

            CategoryEnricher(),

            DBMSEnricher(),

        ]

    def enrich(self, record):

        for enricher in self.enrichers:

            record = enricher.enrich(record)

        return record

    def enrich_records(self, records):

        return [

            self.enrich(record)

            for record in records

        ]
