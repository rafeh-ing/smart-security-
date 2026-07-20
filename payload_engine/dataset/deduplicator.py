"""
Dataset Deduplicator

Removes duplicate payloads.
"""

import pandas as pd


class DatasetDeduplicator:

    def __init__(self):
        pass

    # ---------------------------------------------------------

    def deduplicate(self, df: pd.DataFrame) -> pd.DataFrame:

        if df.empty:
            return df

        initial = len(df)

        # Remove duplicates using payload hash
        if "payload_hash" in df.columns:
            df = df.drop_duplicates(subset=["payload_hash"])

        # Fallback
        elif "payload" in df.columns:
            df = df.drop_duplicates(subset=["payload"])

        removed = initial - len(df)

        print(f"Deduplicator removed {removed} duplicate payloads")

        return df.reset_index(drop=True)
