"""
XSStrike Parser
"""

from pathlib import Path

from .text_parser import TextParser
from .registry import register_parser


@register_parser
class XSStrikeParser(TextParser):

    SOURCE = "xsstrike"

    SUPPORTED_EXTENSIONS = [
        ".txt",
        ".lst",
        ".list",
        ".json",
    ]

    def discover_files(self):

        files = []

        for ext in self.SUPPORTED_EXTENSIONS:

            files.extend(
                self.root_directory.rglob(f"*{ext}")
            )

        print(
            f"[XSStrike] Found {len(files)} payload files"
        )

        return sorted(files)
