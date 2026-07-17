"""
Parser Manager

Discovers repositories, loads the appropriate parser,
runs every parser, enriches payloads,
and returns one merged DataFrame.
"""

from pathlib import Path

import pandas as pd

from payload_engine.parsers.auto_loader import load_all_parsers
from payload_engine.parsers.registry import get_all_parsers
from payload_engine.enrichers.enrichment_pipeline import EnrichmentPipeline


class ParserManager:

    def __init__(self, repositories):
        """
        Parameters
        ----------
        repositories : dict

        Example:

        {
            "sqlmap": "/home/user/tools/sqlmap",
            "patt": "/home/user/PayloadsAllTheThings",
            ...
        }
        """

        load_all_parsers()

        self.repositories = repositories

        self.parsers = []

        self.pipeline = EnrichmentPipeline()

    # ---------------------------------------------------------

    def discover(self):

        print("=" * 60)
        print("Discovering repositories")
        print("=" * 60)

        registry = get_all_parsers()

        for source, parser_class in registry.items():

            if source not in self.repositories:
                continue

            root = Path(self.repositories[source])

            if not root.exists():
                continue

            parser = parser_class(root)

            self.parsers.append(parser)

            print(f"✓ {source}")

        print()

    # ---------------------------------------------------------

    def parse(self):

        frames = []

        for parser in self.parsers:

            parser.parse()

            # -------------------------------
            # Automatic enrichment
            # -------------------------------

            parser.records = self.pipeline.enrich_records(
                parser.records
            )

            df = parser.dataframe()

            print(
                f"{parser.SOURCE:20} {len(df):6} payloads"
            )

            frames.append(df)

        if not frames:

            return pd.DataFrame()

        dataset = pd.concat(

            frames,

            ignore_index=True,

        )

        return dataset

    # ---------------------------------------------------------

    def run(self):

        self.discover()

        return self.parse()
