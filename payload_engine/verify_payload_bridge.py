"""
verify_payload_bridge.py
Bridges the payload recommender to the verification dispatcher
(Notebook 13) so verify_sql.py / verify_xss.py can consume
recommended payloads instead of a single hardcoded probe.
"""

from recommender import recommend_payloads


def get_verification_payloads(alert_row: dict, top_n: int = 3) -> list:
    recs = recommend_payloads(alert_row, top_n=top_n)
    return [r["payload"] for r in recs]
