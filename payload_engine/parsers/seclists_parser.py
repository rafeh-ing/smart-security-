"""
SecLists Parser
"""

from pathlib import Path

from .text_parser import TextParser
from .registry import register_parser


@register_parser
class SecListsParser(TextParser):

    SOURCE = "seclists"

    SUPPORTED_EXTENSIONS = [
        ".txt",
        ".lst",
        ".list",
    ]

    KEYWORDS = [

        "xss",
        "sql",
        "sqli",
        "traversal",
        "lfi",
        "rfi",
        "ssti",
        "template",
        "cmd",
        "command",
        "injection",
        "nosql",
        "ldap",
        "xxe",
        "xpath",
    ]

    # ---------------------------------------------------------

    def discover_files(self):

        files = []

        for ext in self.SUPPORTED_EXTENSIONS:

            for file in self.root_directory.rglob(f"*{ext}"):

                path = str(file).lower()

                # Skip git files
                if "/.git/" in path:
                    continue

                # Keep only offensive payload lists
                if any(
                    keyword in path
                    for keyword in self.KEYWORDS
                ):
                    files.append(file)

        print(
            f"[SecLists] Found {len(files)} payload files"
        )

        return sorted(files)
