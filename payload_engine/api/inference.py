import numpy as np
import pandas as pd

from payload_engine.api.loader import (
    embedding_model,
    faiss_index,
    payloads,
    xgb_model,
    semantic_features,
    encoders,
)
def semantic_search(query: str, top_k: int = 5):
    """
    Perform semantic search over the payload database.
    """

    query_embedding = embedding_model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    scores, indices = faiss_index.search(
        query_embedding.astype(np.float32),
        top_k
    )

    results = payloads.iloc[indices[0]].copy()

    results["similarity"] = scores[0]

    return results.reset_index(drop=True)

def recommend(query: str, top_k: int = 5):
    """
    Hybrid recommendation pipeline.
    """

    results = semantic_search(query, top_k)

    recommendations = []

    for _, row in results.iterrows():

        features = {}

        embedding = embedding_model.encode(
            [row["payload"]],
            convert_to_numpy=True,
            normalize_embeddings=True
        )[0]

        for i in range(384):
            features[f"emb_{i}"] = float(embedding[i])

        features["length"] = float(row.get("length", 0) or 0)
        features["complexity"] = float(row.get("complexity", 0) or 0)
        features["quality_score"] = float(row.get("quality_score", 0) or 0)
        features["success_rate"] = float(row.get("success_rate", 0) or 0)


        features["average_response_time"] = 0.0

        features["rank_score"] = float(row.get("rank_score", 0) or 0)
        features["times_used"] = float(row.get("times_used", 0) or 0)
        features["times_success"] = float(row.get("times_success", 0) or 0)
        X = pd.DataFrame([features])[semantic_features]

        pred = xgb_model.predict(X)[0]
        proba = xgb_model.predict_proba(X)[0].max()

        attack_family = encoders["attack_family"].inverse_transform([pred])[0]

        recommendations.append({
            "payload": row["payload"],
            "predicted_attack_family": attack_family,
            "confidence": float(proba),
            "similarity": float(row["similarity"]),
            "source": row.get("source", "Unknown"),
        })

    recommendations.sort(
        key=lambda x: x["confidence"],
        reverse=True
    )

    return recommendations
