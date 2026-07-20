import faiss
import joblib
import pandas as pd

from sentence_transformers import SentenceTransformer

from payload_engine.api.config import (
    EMBEDDING_MODEL,
    FAISS_INDEX,
    PAYLOAD_METADATA,
    XGBOOST_MODEL,
    FEATURES,
    ENCODERS,
)

print("Loading SentenceTransformer...")
embedding_model = SentenceTransformer(EMBEDDING_MODEL)

print("Loading FAISS index...")
faiss_index = faiss.read_index(str(FAISS_INDEX))

print("Loading payload metadata...")
if PAYLOAD_METADATA.suffix == ".json":
    payloads = pd.read_json(PAYLOAD_METADATA)
else:
    payloads = pd.read_csv(PAYLOAD_METADATA, low_memory=False)

print("Loading XGBoost model...")
xgb_model = joblib.load(XGBOOST_MODEL)

print("Loading feature list...")
semantic_features = joblib.load(FEATURES)

print("Loading label encoders...")
encoders = joblib.load(ENCODERS)

print()
print("========== READY ==========")
print(f"Payloads : {len(payloads):,}")
print(f"Vectors  : {faiss_index.ntotal:,}")
print(f"Features : {len(semantic_features)}")
print("===========================")
