from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# AI artifacts
ARTIFACTS = PROJECT_ROOT / "payload_engine" / "artifacts"
MODELS = PROJECT_ROOT / "models"

# Files
FAISS_INDEX = ARTIFACTS / "payload_index.faiss"
PAYLOAD_METADATA = ARTIFACTS / "payload_metadata.json"

XGBOOST_MODEL = MODELS / "semantic_xgboost.joblib"
FEATURES = MODELS / "semantic_features.joblib"
ENCODERS = MODELS / "label_encoders.joblib"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
