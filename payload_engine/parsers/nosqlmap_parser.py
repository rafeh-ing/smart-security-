"""
NoSQLMap Parser
"""

from pathlib import Path

from .text_parser import TextParser
from .registry import register_parser


@register_parser
class NoSQLMapParser(TextParser):

    SOURCE = "nosqlmap"

    SUPPORTED_EXTENSIONS = [
        ".txt",
        ".lst",
        ".list",
        ".js",
        ".json",
        ".py",
    ]

    KEYWORDS = [

        "mongo",
        "nosql",
        "payload",
        "inject",
        "bypass",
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
            f"[NoSQLMap] Found {len(files)} payload files"
        )

        return sorted(files)
