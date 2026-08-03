import sys
import platform
import json
from pathlib import Path
import pandas as pd

class RunData:
    RUN_DIR = Path("runs/latest")
    MODEL_METADATA_FILE = Path("processed/ml/security_feature_metadata.json")

    @classmethod
    def exists(cls) -> bool:
        return cls.RUN_DIR.exists()

    @classmethod
    def _load_json(cls, path: Path):
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    @classmethod
    def load(cls, filename: str):
        return cls._load_json(cls.RUN_DIR / filename)

    @classmethod
    def metadata(cls) -> dict:
        data = cls.load("metadata.json")
        if isinstance(data, dict):
            return data
        return {"run": cls.RUN_DIR.name, "source": "-", "alerts": 0, "timestamp": "-"}

    @classmethod
    def report(cls) -> dict:
        return cls.load("report.json") or {}

    @classmethod
    def model_metadata(cls) -> dict:
        data = cls._load_json(cls.MODEL_METADATA_FILE)
        return data if isinstance(data, dict) else {}

    @classmethod
    def analysis(cls) -> pd.DataFrame:
        data = cls.load("analysis.json")
        if data is None:
            data = cls.load("analyzed.json")
        if isinstance(data, dict) and "predictions" in data:
            data = data["predictions"]
        return pd.DataFrame(data or [])

    @classmethod
    def verification(cls) -> pd.DataFrame:
        data = cls.load("verification.json")
        return pd.DataFrame(data or [])

    @classmethod
    def verification_data(cls) -> pd.DataFrame:
        verif_path = Path("processed/ml/verified_predictions.csv")
        if not verif_path.exists():
            return pd.DataFrame()
        df = pd.read_csv(verif_path)
        if 'status' in df.columns:
            df = df.rename(columns={'status': 'final_verdict'})
        return df

    @classmethod
    def merged_data(cls) -> pd.DataFrame:
        analysis_df = cls.analysis()
        if analysis_df.empty:
            return analysis_df

        notebook_df = cls.verification_data()
        if notebook_df.empty:
            analysis_df['final_verdict'] = 'Not Verified'
            analysis_df['verification_logs'] = None
            return analysis_df

        if 'final_verdict' not in notebook_df.columns:
            notebook_df['final_verdict'] = 'Not Verified'
        if 'verification_logs' not in notebook_df.columns:
            notebook_df['verification_logs'] = None

        merge_cols = ['url', 'alert']
        if not all(c in analysis_df.columns for c in merge_cols) or \
           not all(c in notebook_df.columns for c in merge_cols):
            analysis_df['final_verdict'] = 'Not Verified'
            analysis_df['verification_logs'] = None
            return analysis_df

        analysis_df[merge_cols] = analysis_df[merge_cols].astype(str)
        notebook_df[merge_cols] = notebook_df[merge_cols].astype(str)

        merged = analysis_df.merge(
            notebook_df[merge_cols + ['final_verdict', 'verification_logs']],
            on=merge_cols,
            how='left'
        )

        runtime_path = Path("processed/runtime/manual_verifications.csv")
        if runtime_path.exists():
            manual_df = pd.read_csv(runtime_path)
            if all(c in manual_df.columns for c in merge_cols) and \
               'final_verdict' in manual_df.columns and \
               'verification_logs' in manual_df.columns:
                manual_df[merge_cols] = manual_df[merge_cols].astype(str)
                merged = merged.merge(
                    manual_df[merge_cols + ['final_verdict', 'verification_logs']],
                    on=merge_cols,
                    how='left',
                    suffixes=('', '_manual')
                )
                # --- FIX: only proceed if columns exist ---
                if 'final_verdict_manual' in merged.columns and 'verification_logs_manual' in merged.columns:
                    mask = merged['final_verdict_manual'].notna()
                    merged.loc[mask, 'final_verdict'] = merged.loc[mask, 'final_verdict_manual']
                    merged.loc[mask, 'verification_logs'] = merged.loc[mask, 'verification_logs_manual']
                    merged = merged.drop(columns=['final_verdict_manual', 'verification_logs_manual'])

        merged['final_verdict'] = merged['final_verdict'].fillna('Not Verified')
        merged['verification_logs'] = merged['verification_logs'].fillna('')

        def ensure_logs_str(x):
            if isinstance(x, dict):
                return json.dumps(x)
            return str(x) if x else ''
        merged['verification_logs'] = merged['verification_logs'].apply(ensure_logs_str)

        return merged
