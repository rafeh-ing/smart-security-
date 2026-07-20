"""
Dalfox Parser
"""

from pathlib import Path

from .text_parser import TextParser
from .registry import register_parser


@register_parser
class DalfoxParser(TextParser):

    SOURCE = "dalfox"

    SUPPORTED_EXTENSIONS = [
        ".txt",
        ".json",
        ".yaml",
        ".yml",
    ]

    KEYWORDS = [
        "xss",
        "payload",
        "bypass",
        "polyglot",
        "dalfox",
    ]

    def discover_files(self):

        files = []

        for ext in self.SUPPORTED_EXTENSIONS:

            for file in self.root_directory.rglob(f"*{ext}"):

                path = str(file).lower()

                if "/.git/" in path:
                    continue

                if any(
                    keyword in path
                    for keyword in self.KEYWORDS
                ):
                    files.append(file)

        print(
            f"[Dalfox] Found {len(files)} payload files"
        )

        return sorted(files)
