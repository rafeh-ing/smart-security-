"""
Generic Text Parser
"""

from pathlib import Path

from .base_parser import BaseParser


class TextParser(BaseParser):

    def text_files(self):

        exts = {
            ".txt",
            ".lst",
            ".list",
            ".payload",
            ".sql"
        }

        files = []

        for f in self.root.rglob("*"):

            if f.suffix.lower() in exts:
                files.append(f)

        return sorted(files)

    def read_lines(self, file: Path):

        text = self.read_text(file)

        return [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]
