"""
recommender.py
F3.1 (context analysis) + F3.2 (recommendation) combined.
Takes a normalized alert row (same schema as the ML pipeline)
and returns a ranked, context-filtered payload list.
"""

from payload_library import PAYLOAD_LIBRARY

RISK_ORDER = {"high": 3, "medium": 2, "low": 1, "info": 0}


def recommend_payloads(alert: dict, top_n: int = 5) -> list:
    """
    alert expects keys matching the existing normalized schema:
        - category         (e.g. "SQL Injection")
        - param_location    ("query" or "body_or_header")
        - method            ("GET", "POST", ...)

    Returns a list of payload dicts, ranked by relevance.
    """
    category = alert.get("category")
    param_location = alert.get("param_location", "body_or_header")
    method = alert.get("method", "GET")

    candidates = PAYLOAD_LIBRARY.get(category)
    if not candidates:
        return []  # unknown category -> no blind guessing

    filtered = [
        p for p in candidates
        if param_location in p["context"] and method in p["method"]
    ]

    if not filtered:
        filtered = [{**p, "context_match": False} for p in candidates]
    else:
        filtered = [{**p, "context_match": True} for p in filtered]

    filtered.sort(
        key=lambda p: (p["context_match"], RISK_ORDER.get(p["risk"], 0)),
        reverse=True
    )

    return filtered[:top_n]
