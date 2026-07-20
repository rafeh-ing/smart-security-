"""
HackTricks Parser
"""

from .markdown_parser import MarkdownParser
from .registry import register_parser


@register_parser
class HackTricksParser(MarkdownParser):

    SOURCE = "hacktricks"

    def discover_files(self):

        files = list(self.root_directory.rglob("*.md"))

        files = [
            f for f in files
            if ".git" not in str(f)
            and ".github" not in str(f)
        ]

        print(f"[HackTricks] Found {len(files)} markdown files")

        return files
