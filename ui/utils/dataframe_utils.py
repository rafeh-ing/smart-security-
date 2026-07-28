import pandas as pd


def ensure_columns(df: pd.DataFrame):

    defaults = {

        "alert": "",

        "url": "",

        "risk": "Unknown",

        "parameter": "",

        "evidence": "",

        "prediction": 0,

        "probability": 0.0,

        "final_verdict": "Unknown",

        "category": "Unknown",

        "payloads": [],

    }

    for column, value in defaults.items():

        if column not in df.columns:

            df[column] = value

    return df
