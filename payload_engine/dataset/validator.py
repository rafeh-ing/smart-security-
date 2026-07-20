"""
Dataset Validator

Validates payload records before dataset export.
"""

import pandas as pd


class DatasetValidator:

    def __init__(self):
        pass

    # ---------------------------------------------------------

    def validate(self, df: pd.DataFrame) -> pd.DataFrame:

        if df.empty:
            return df

        initial = len(df)

        # Remove rows without payload
        df = df[df["payload"].notna()]

        # Remove empty payloads
        df = df[df["payload"].str.strip() != ""]

        # Remove payloads that are too short
        df = df[df["payload"].str.len() >= 2]

        removed = initial - len(df)

        print(f"Validator removed {removed} invalid payloads")

        return df.reset_index(drop=True)
