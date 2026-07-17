"""
Repository Parser

Intermediate class between BaseParser and format-specific parsers.

Responsibilities
----------------
- Repository scanning
- File discovery
- Collection statistics
- Generic filtering
"""

from pathlib import Path

from .base_parser import BaseParser


class RepositoryParser(BaseParser):

    SUPPORTED_EXTENSIONS = ()

    def scan_files(self):
        """
        Recursively find all supported files.
        """

        files = []

        for ext in self.SUPPORTED_EXTENSIONS:
            files.extend(self.root.rglob(f"*{ext}"))

        return sorted(files)

    def total_files(self):

        return len(self.scan_files())

    def repository_name(self):

        return self.root.name

    def statistics(self):

        print("=" * 60)
        print(self.repository_name())
        print("=" * 60)
        print("Files :", self.total_files())
        print("Payloads :", len(self.records))
        print()
