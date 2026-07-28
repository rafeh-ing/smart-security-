from pathlib import Path

import joblib
import pandas as pd


MODEL = joblib.load("models/xgboost.pkl")


class MLService:

    FEATURE_ORDER = list(MODEL.feature_names_in_)

    @staticmethod
    def predict(features: dict):

        df = pd.DataFrame([features])

        for col in MLService.FEATURE_ORDER:

            if col not in df.columns:
                df[col] = 0

        df = df[MLService.FEATURE_ORDER]

        probability = float(
            MODEL.predict_proba(df)[0][1]
        )

        prediction = int(
            MODEL.predict(df)[0]
        )

        return {

            "prediction": prediction,

            "probability": probability

        }
