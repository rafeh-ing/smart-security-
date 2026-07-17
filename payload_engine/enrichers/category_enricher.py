"""
Category Enricher

Infers the vulnerability category from
the payload and source path.
"""

from pathlib import Path

from .base_enricher import BaseEnricher


class CategoryEnricher(BaseEnricher):

    NAME = "category"

    PATH_RULES = {

        "sql": "SQL Injection",

        "xss": "Cross Site Scripting",

        "ssti": "Server Side Template Injection",

        "template": "Server Side Template Injection",

        "xxe": "XML External Entity",

        "xpath": "XPath Injection",

        "ldap": "LDAP Injection",

        "command": "Command Injection",

        "cmd": "Command Injection",

        "lfi": "Local File Inclusion",

        "rfi": "Remote File Inclusion",

        "nosql": "NoSQL Injection",

        "graphql": "GraphQL Injection",

        "csrf": "Cross Site Request Forgery",

        "ssrf": "Server Side Request Forgery",

        "redirect": "Open Redirect",

        "crlf": "CRLF Injection",

        "prototype": "Prototype Pollution",

        "jwt": "JWT",

    }

    def enrich(self, record):

        if record.get("category"):
            return record

        path = str(
            record.get("source_file", "")
        ).lower()

        for keyword, category in self.PATH_RULES.items():

            if keyword in path:

                record["category"] = category

                break

        return record
