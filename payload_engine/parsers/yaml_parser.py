"""
Generic YAML Parser
"""

from pathlib import Path

import yaml

from .base_parser import BaseParser


class YAMLParser(BaseParser):

    # ---------------------------------------------------------

    def load_yaml(self, file: Path):

        try:

            with open(file, "r", encoding="utf-8") as f:

                return yaml.safe_load(f)

        except Exception:

            return None

    # ---------------------------------------------------------

    def discover_files(self):

        files = list(self.root_directory.rglob("*.yaml"))
        files += list(self.root_directory.rglob("*.yml"))

        return sorted(files)

    # ---------------------------------------------------------

    def extract_strings(self, obj):

        payloads = []

        if isinstance(obj, dict):

            for value in obj.values():

                payloads.extend(
                    self.extract_strings(value)
                )

        elif isinstance(obj, list):

            for item in obj:

                payloads.extend(
                    self.extract_strings(item)
                )

        elif isinstance(obj, str):

            payloads.append(obj)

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

            "{{",

            "baseurl",

            "path",

            "raw",

            "get",

            "post",

            "put",

            "delete",

            "<script",

            "union",

            "select",

            "../",

            "${",

            "`",

            "$(",

            "curl",

            "wget",

            "cmd",

            "powershell",

            "bash",

            "sh ",

            "http://",

            "https://",

        ]

        return any(
            token in lower
            for token in indicators
        )

    # ---------------------------------------------------------

    def parse(self):

        files = self.discover_files()

        print(
            f"[{self.SOURCE}] Found {len(files)} YAML files"
        )

        for file in files:

            data = self.load_yaml(file)

            if data is None:
                continue

            seen = set()

            for payload in self.extract_strings(data):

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
