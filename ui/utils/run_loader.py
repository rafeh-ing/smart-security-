import json

from pathlib import Path

import pandas as pd


class RunLoader:

    @staticmethod
    def latest():

        runs = sorted(Path("runs").glob("run_*"))

        if not runs:
            return None

        run = runs[-1]

        return {

            "path": run,

            "analysis": RunLoader._load_df(run / "analysis.json"),

            "verification": RunLoader._load_df(run / "verification.json"),

            "report": RunLoader._load_json(run / "report.json"),

            "metadata": RunLoader._load_json(run / "metadata.json"),

        }

    @staticmethod
    def _load_json(path):

        if not path.exists():
            return {}

        with open(path) as f:
            return json.load(f)

    @staticmethod
    def _load_df(path):

        if not path.exists():
            return pd.DataFrame()

        with open(path) as f:
            return pd.DataFrame(json.load(f))
