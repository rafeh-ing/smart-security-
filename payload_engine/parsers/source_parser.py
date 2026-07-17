"""
Generic Source Code Parser
"""

import re

from .base_parser import BaseParser


class SourceParser(BaseParser):

    STRING_PATTERN = re.compile(
        r'["\']([^"\']{3,})["\']'
    )

    def extract_strings(self, text):

        return self.STRING_PATTERN.findall(text)

    def python_files(self):

        return sorted(self.root.rglob("*.py"))

    def go_files(self):

        return sorted(self.root.rglob("*.go"))

    def javascript_files(self):

        return sorted(self.root.rglob("*.js"))
