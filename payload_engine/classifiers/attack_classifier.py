"""
Attack Family Classifier
"""

import re


class AttackClassifier:

    RULES = {

        "SQL Injection": [
            r"\bunion\b",
            r"\bselect\b",
            r"\binsert\b",
            r"\bupdate\b",
            r"\bdelete\b",
            r"\bdrop\b",
            r"\bor\s+1=1",
            r"information_schema",
            r"xp_cmdshell",
            r"sleep\s*\(",
            r"benchmark\s*\(",
            r"extractvalue\s*\(",
            r"updatexml\s*\(",
        ],

        "XSS": [
            r"<script",
            r"javascript:",
            r"onerror=",
            r"onload=",
            r"alert\s*\(",
            r"prompt\s*\(",
            r"confirm\s*\(",
            r"<img",
            r"<svg",
        ],

        "Path Traversal": [
            r"\.\./",
            r"\.\.\\\\",
            r"/etc/passwd",
            r"boot.ini",
            r"win.ini",
        ],

        "Command Injection": [
            r"\|\|",
            r"&&",
            r";",
            r"`.+`",
            r"\$\(",
            r"\bcurl\b",
            r"\bwget\b",
            r"\bbash\b",
            r"\bsh\b",
            r"\bping\b",
            r"\bnc\b",
        ],

        "SSTI": [
            r"\{\{.*\}\}",
            r"\$\{.*\}",
            r"<%.*%>",
        ],

        "XXE": [
            r"<!entity",
            r"<!doctype",
            r"system\s+\"",
        ],

        "LDAP Injection": [
            r"\(\|",
            r"\(&",
            r"\*\)",
        ],

        "NoSQL Injection": [
            r"\$ne",
            r"\$gt",
            r"\$where",
            r"\$regex",
        ],

        "XPath Injection": [
            r"count\(",
            r"contains\(",
            r"local-name",
        ],

        "Open Redirect": [
            r"redirect=",
            r"url=",
            r"next=",
        ],
    }

    def classify(self, payload: str):

        if not payload:
            return "Unknown"

        text = payload.lower()

        for family, rules in self.RULES.items():

            for rule in rules:

                if re.search(rule, text):

                    return family

        return "Unknown"
