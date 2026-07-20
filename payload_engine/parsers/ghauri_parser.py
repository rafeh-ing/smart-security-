"""
Ghauri Parser
"""

from pathlib import Path

from .sqlmap_parser import SQLMapParser
from .registry import register_parser


@register_parser
class GhauriParser(SQLMapParser):

    SOURCE = "ghauri"

    def discover_files(self):

        files = list(
            self.root_directory.rglob("*.xml")
        )

        print(
            f"[Ghauri] Found {len(files)} XML files"
        )

        return sorted(files)
