"""
Parser Manager

Automatically discovers and executes all registered parsers.
"""

from pathlib import Path
import pandas as pd

from .registry import get_registered_parsers


class ParserManager:

    def __init__(self):

        self.parsers = []

    def discover(self, root_mapping: dict):
        """
        Instantiate every registered parser.

        root_mapping example:

        {
            "SQLMapParser": Path(...),
            "PATTParser": Path(...),
        }
        """

        self.parsers.clear()

        for name, cls in get_registered_parsers().items():

            if name in root_mapping:

                self.parsers.append(
                    cls(root_mapping[name])
                )

    def parse_all(self):

        datasets = []

        print("=" * 70)
        print("Running parsers")
        print("=" * 70)

        for parser in self.parsers:

            print(f"→ {parser.__class__.__name__}")

            parser.parse()

            df = parser.dataframe()

            print(f"   {len(df)} payloads")

            datasets.append(df)

        if not datasets:

            return pd.DataFrame()

        return pd.concat(
            datasets,
            ignore_index=True
        )
