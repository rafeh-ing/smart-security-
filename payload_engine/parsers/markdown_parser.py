"""
Universal Markdown Parser

Extracts payloads from Markdown-based offensive security repositories.
"""

import re

from .base_parser import BaseParser


class MarkdownParser(BaseParser):

    CODE_BLOCK_RE = re.compile(
        r"```(?:[\w+-]*)?\n(.*?)```",
        re.DOTALL,
    )

    INLINE_CODE_RE = re.compile(
        r"`([^`\n]{2,500})`"
    )

    # ---------------------------------------------------------
    # NEW
    # ---------------------------------------------------------

    def parse(self):

        files = self.discover_files()

        print(
            f"[{self.SOURCE}] Found {len(files)} markdown files"
        )

        for file in files:

            self.parse_markdown(file)

        return self.records

    # ---------------------------------------------------------

    def extract_code_blocks(self, text):

        return [
            block.strip()
            for block in self.CODE_BLOCK_RE.findall(text)
            if block.strip()
        ]

    # ---------------------------------------------------------

    def extract_inline(self, text):

        return [
            code.strip()
            for code in self.INLINE_CODE_RE.findall(text)
            if code.strip()
        ]

    # ---------------------------------------------------------

    def extract_bullets(self, text):

        payloads = []

        for line in text.splitlines():

            line = line.strip()

            if line.startswith("- "):
                payloads.append(line[2:].strip())

            elif line.startswith("* "):
                payloads.append(line[2:].strip())

            elif line.startswith("+ "):
                payloads.append(line[2:].strip())

        return payloads

    # ---------------------------------------------------------

    def extract_tables(self, text):

        payloads = []

        for line in text.splitlines():

            if "|" not in line:
                continue

            for cell in line.split("|"):

                cell = cell.strip()

                if cell:
                    payloads.append(cell)

        return payloads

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
            "..\\",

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
            "\\x",
        ]

        return any(
            token in lower
            for token in indicators
        )

    # ---------------------------------------------------------

    def parse_markdown(self, file):

        try:

            text = file.read_text(
                encoding="utf-8",
                errors="ignore",
            )

        except Exception:

            return

        payloads = []

        payloads.extend(
            self.extract_code_blocks(text)
        )

        payloads.extend(
            self.extract_inline(text)
        )

        payloads.extend(
            self.extract_bullets(text)
        )

        payloads.extend(
            self.extract_tables(text)
        )

        seen = set()

        for payload in payloads:

            payload = self.normalize_text(payload)

            if payload in seen:
                continue

            seen.add(payload)

            if not self.looks_like_payload(payload):
                continue

            self.create_record(
                payload=payload,
                source=self.SOURCE,
                source_file=str(file),
            )
