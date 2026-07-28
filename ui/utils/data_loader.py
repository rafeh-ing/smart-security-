"""
data_loader.py

Centralized loader for the latest analysis run.

Responsibilities
----------------
- Load JSON artifacts from runs/latest
- Load ML model metadata
- Return pandas DataFrames where appropriate
- Never raise exceptions if optional files are missing
"""
import sys
import platform

from pathlib import Path
import json

import pandas as pd


class RunData:
    """Utility class used by the Streamlit dashboard."""

    RUN_DIR = Path("runs/latest")
    MODEL_METADATA_FILE = Path("processed/ml/security_feature_metadata.json")

    # --------------------------------------------------
    # Generic helpers
    # --------------------------------------------------

    @classmethod
    def exists(cls) -> bool:
        return cls.RUN_DIR.exists()

    @classmethod
    def _load_json(cls, path: Path):
        """Safely load a JSON file."""

        if not path.exists():
            return None

        with open(path, encoding="utf-8") as f:
            return json.load(f)

    @classmethod
    def load(cls, filename: str):
        """Load a file from runs/latest."""

        return cls._load_json(cls.RUN_DIR / filename)

    # --------------------------------------------------
    # Run metadata
    # --------------------------------------------------

    @classmethod
    def metadata(cls) -> dict:
        data = cls.load("metadata.json")

        if isinstance(data, dict):
            return data

        return {
            "run": cls.RUN_DIR.name,
            "source": "-",
            "alerts": 0,
            "timestamp": "-",
        }

    @classmethod
    def report(cls) -> dict:
        return cls.load("report.json") or {}
    @classmethod
    def model_info(cls):
        return cls.model_metadata()


    @classmethod
    def payload_metadata(cls):
        path = Path("payload_engine/artifacts/payload_metadata.json")

        if not path.exists():
            return {}

        with open(path, encoding="utf-8") as f:
            return json.load(f)


    @classmethod
    def environment(cls):
        return {
            "python": sys.version.split()[0],
            "platform": platform.system(),
    }
    # --------------------------------------------------
    # Machine Learning metadata
    # --------------------------------------------------

    @classmethod
    def model_metadata(cls) -> dict:
        """
        Load metadata describing the deployed ML model.

        This comes from:
            processed/ml/security_feature_metadata.json
        """

        data = cls._load_json(cls.MODEL_METADATA_FILE)

        if isinstance(data, dict):
            return data

        return {}

    # --------------------------------------------------
    # Analysis results
    # --------------------------------------------------

    @classmethod
    def analysis(cls) -> pd.DataFrame:
        """
        Load inference results.

        Supports both the new and legacy filenames.
        """

        data = cls.load("analysis.json")

        if data is None:
            data = cls.load("analyzed.json")

        return pd.DataFrame(data or [])

    @classmethod
    def verification(cls) -> pd.DataFrame:
        """
        Load verification output.
        """

        data = cls.load("verification.json")

        return pd.DataFrame(data or [])
