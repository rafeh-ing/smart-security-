"""
Generic Text Parser
"""

from pathlib import Path

from .base_parser import BaseParser


class TextParser(BaseParser):

    SUPPORTED_EXTENSIONS = [
        ".txt",
        ".lst",
        ".list",
    ]

    # ---------------------------------------------------------

    def discover_files(self):

        files = []

        for ext in self.SUPPORTED_EXTENSIONS:

            files.extend(
                self.root_directory.rglob(f"*{ext}")
            )

        return sorted(files)

    # ---------------------------------------------------------

    def looks_like_payload(self, text):

        if not text:
            return False

        text = text.strip()

        if len(text) < 2:
            return False

        if len(text) > 500:
            return False

        lower = text.lower()

        indicators = [

            "<script",
            "javascript:",
            "onerror=",
            "onload=",

            "union",
            "select",
            "sleep(",
            "benchmark(",
            "waitfor",
            "extractvalue",
            "updatexml",

            "xp_cmdshell",

            "../",
            "..\\\\",

            "${",
            "{{",

            "%0a",
            "%0d",

            "'",
            "\"",
            ";",
            "|",
            "&&",
            "$(",
            "`",

            "<?php",
            "<%",
            "\\\\x",
        ]

        return any(
            token in lower
            for token in indicators
        )

    # ---------------------------------------------------------

    def parse_file(self, file: Path):

        try:

            with open(
                file,
                "r",
                encoding="utf-8",
                errors="ignore",
            ) as f:

                for line in f:

                    payload = self.normalize_text(line)

                    if not payload:
                        continue

                    if not self.looks_like_payload(payload):
                        continue

                    self.create_record(

                        payload=payload,

                        source=self.SOURCE,

                        source_file=str(file),
                    )

        except Exception:

            pass

    # ---------------------------------------------------------

    def parse(self):

        files = self.discover_files()

        print(
            f"[{self.SOURCE}] Found {len(files)} text files"
        )

        for file in files:

            self.parse_file(file)
