"""
PayloadsAllTheThings Parser
"""

from pathlib import Path

from .markdown_parser import MarkdownParser
from .registry import register_parser


@register_parser
class PATTParser(MarkdownParser):

    SOURCE = "payloadsallthethings"

    SUPPORTED_EXTENSIONS = [".md"]

    CATEGORY_MAP = {
        "SQL Injection": "SQL Injection",
        "Cross Site Scripting": "Cross Site Scripting",
        "Command Injection": "Command Injection",
        "Server Side Template Injection": "SSTI",
        "NoSQL Injection": "NoSQL Injection",
        "LDAP Injection": "LDAP Injection",
        "XPath Injection": "XPath Injection",
        "XXE Injection": "XXE",
        "CRLF Injection": "CRLF",
        "File Inclusion": "LFI/RFI",
        "Prototype Pollution": "Prototype Pollution",
        "GraphQL Injection": "GraphQL Injection",
        "CSV Injection": "CSV Injection",
    }

    def parse(self):

        files = self.scan_files()

        print(f"[PATT] Found {len(files)} markdown files")

        for file in files:

            self.parse_markdown(file)
