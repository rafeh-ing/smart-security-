from urllib.parse import urlparse


class FeatureService:
    """
    Converts a ZAP alert into ML-friendly features.

    This service is independent from the ML model.
    """

    RISK_MAP = {
        "Informational": 0,
        "Low": 1,
        "Medium": 2,
        "High": 3,
    }

    CATEGORY_MAP = {
        "sql": "Injection",
        "xss": "Cross Site Scripting",
        "csrf": "CSRF",
        "directory": "Information Disclosure",
        "cookie": "Cookie",
        "header": "HTTP Security",
        "path": "Path Traversal",
        "redirect": "Open Redirect",
        "command": "Command Injection",
        "xml": "XXE",
    }

    @staticmethod
    def category(alert_name: str):

        name = (alert_name or "").lower()

        for key, value in FeatureService.CATEGORY_MAP.items():

            if key in name:
                return value

        return "Other"

    @staticmethod
    def extract(alert: dict):

        url = alert.get("url", "")

        evidence = alert.get("evidence", "")

        parameter = alert.get("parameter", "")

        parsed = urlparse(url)

        path_depth = len(
            [p for p in parsed.path.split("/") if p]
        )

        return {

            "category": FeatureService.category(
                alert.get("alert")
            ),

            "risk_score": FeatureService.RISK_MAP.get(
                alert.get("risk"),
                0
            ),

            "url_depth": path_depth,

            "has_parameter": int(bool(parameter)),

            "parameter_length": len(parameter),

            "evidence_length": len(evidence),

            "url_length": len(url),

            "has_https": int(
                parsed.scheme == "https"
            ),

            "contains_query": int(
                "?" in url
            ),

        }
